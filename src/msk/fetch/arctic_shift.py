"""Fetch historical posts in bulk from Arctic Shift (no auth).

Arctic Shift (https://arctic-shift.photon-reddit.com) is a free Pushshift
successor that archives Reddit submissions. The posts search endpoint caps a
single request at 100 items, so for larger pulls we page forward using a
``created_utc`` date cursor (sort=asc, advancing ``after`` past the last item).

API reference:
https://github.com/ArthurHeitmann/arctic_shift/blob/master/api/README.md
"""

from __future__ import annotations

import time
from typing import Any

import httpx

from .. import config
from .normalize import normalize_comment, normalize_post

_ENDPOINT = "https://arctic-shift.photon-reddit.com/api/posts/search"
_COMMENTS_ENDPOINT = "https://arctic-shift.photon-reddit.com/api/comments/search"
_PAGE_SIZE = 100


def fetch_historical(
    limit: int = 500,
    after: str | int | None = None,
    before: str | int | None = None,
    query: str | None = None,
    subreddit: str | None = None,
    newest_first: bool = True,
) -> list[dict[str, Any]]:
    """Return up to ``limit`` archived posts, paging by date cursor.

    ``after``/``before`` may be ISO dates (``2024-01-01``) or epoch seconds.
    With ``newest_first`` (the default) the archive is walked backwards from
    the most recent post; set it False to walk forward from the oldest.
    Pass ``query`` to keyword-filter.
    """
    subreddit = subreddit or config.SUBREDDIT
    headers = {"User-Agent": config.USER_AGENT}
    sort = "desc" if newest_first else "asc"

    posts: list[dict[str, Any]] = []
    # Walking backwards moves the `before` bound down; forwards moves `after` up.
    cursor: str | int | None = before if newest_first else after
    seen_ids: set[str] = set()

    with httpx.Client(timeout=config.REQUEST_TIMEOUT, headers=headers) as client:
        while len(posts) < limit:
            page_size = min(_PAGE_SIZE, limit - len(posts))
            params: dict[str, Any] = {
                "subreddit": subreddit,
                "limit": page_size,
                "sort": sort,
            }
            if newest_first:
                if cursor is not None:
                    params["before"] = cursor
                if after is not None:
                    params["after"] = after
            else:
                if cursor is not None:
                    params["after"] = cursor
                if before is not None:
                    params["before"] = before
            if query:
                params["query"] = query

            batch = _get_with_retry(client, params)
            if not batch:
                break

            new_in_batch = 0
            last_created: float | None = None
            for raw in batch:
                pid = raw.get("id", "")
                last_created = raw.get("created_utc", last_created)
                if pid and pid in seen_ids:
                    continue
                if pid:
                    seen_ids.add(pid)
                posts.append(normalize_post(raw, source="arctic_shift"))
                new_in_batch += 1

            # No progress (all dupes) or last page reached -> stop.
            if new_in_batch == 0 or len(batch) < page_size or last_created is None:
                break

            # Step the cursor just past the last item's timestamp.
            cursor = int(last_created) + (-1 if newest_first else 1)
            time.sleep(config.REQUEST_DELAY)

    return posts[:limit]


def fetch_comments(
    link_id: str, limit: int = 100, client: httpx.Client | None = None
) -> list[dict[str, Any]]:
    """Return up to ``limit`` comments for one submission id."""
    owns_client = client is None
    if client is None:
        client = httpx.Client(
            timeout=config.REQUEST_TIMEOUT,
            headers={"User-Agent": config.USER_AGENT},
        )
    try:
        raw = _get_with_retry(
            client,
            {"link_id": link_id, "limit": min(limit, _PAGE_SIZE)},
            endpoint=_COMMENTS_ENDPOINT,
        )
        return [normalize_comment(c) for c in raw]
    finally:
        if owns_client:
            client.close()


def attach_comments(
    posts: list[dict[str, Any]],
    per_post: int = 60,
    min_comments: int = 1,
) -> list[dict[str, Any]]:
    """Attach a ``comments`` list to each post, in place.

    Threads are the unit of annotation, and the prompts need commenter
    replies to separate confirmed root causes from community hypotheses.

    Each fetch costs one request plus a rate-limit delay, so threads whose
    reported ``num_comments`` is below ``min_comments`` are skipped (their
    comment list is set empty without a request). With the default of 1 this
    only skips threads that have no comments to fetch anyway — on a month of
    r/vibecoding that is ~half of them, roughly halving the wall time.
    """
    headers = {"User-Agent": config.USER_AGENT}
    to_fetch = [
        p for p in posts
        if p.get("id") and (p.get("num_comments") or 0) >= min_comments
    ]
    total = len(to_fetch)
    with httpx.Client(timeout=config.REQUEST_TIMEOUT, headers=headers) as client:
        done = 0
        for post in posts:
            pid = post.get("id")
            if not pid or (post.get("num_comments") or 0) < min_comments:
                post["comments"] = []
                continue
            try:
                post["comments"] = fetch_comments(pid, per_post, client=client)
            except Exception:
                # A thread without comments is still analyzable; don't abort
                # a long collection run over one failed fetch.
                post["comments"] = []
            done += 1
            if done % 100 == 0:
                print(f"[comments] {done}/{total} threads fetched", flush=True)
            time.sleep(config.REQUEST_DELAY)
    return posts


def _get_with_retry(
    client: httpx.Client,
    params: dict[str, Any],
    endpoint: str = _ENDPOINT,
) -> list[dict[str, Any]]:
    """GET a search endpoint with backoff; return the ``data`` list.

    Arctic Shift signals server-side rate limiting with HTTP 422 and a body
    like ``{"error": "Timeout. Maybe slow down a bit"}``, so 422 is treated
    as retryable rather than fatal.
    """
    delay = config.REQUEST_DELAY
    last_detail: str = ""
    for _ in range(config.MAX_RETRIES):
        resp = client.get(endpoint, params=params)
        if resp.status_code == 200:
            payload = resp.json()
            # The endpoint wraps results in {"data": [...]}.
            if isinstance(payload, dict):
                return payload.get("data", []) or []
            if isinstance(payload, list):
                return payload
            return []

        last_detail = f"HTTP {resp.status_code}"
        if resp.status_code in (422, 429, 500, 502, 503):
            # Surface the API's own message when it sends one.
            try:
                err = resp.json().get("error")
                if err:
                    last_detail = f"HTTP {resp.status_code}: {err}"
            except Exception:
                pass
            time.sleep(delay)
            delay *= 2
            continue
        resp.raise_for_status()
    raise RuntimeError(
        f"Arctic Shift kept failing ({last_detail}) after "
        f"{config.MAX_RETRIES} attempts. It rate-limits aggressively — "
        f"retry later or raise config.REQUEST_DELAY."
    )
