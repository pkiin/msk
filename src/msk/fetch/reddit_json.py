"""Fetch recent posts from Reddit's public JSON endpoint (no auth).

Reddit exposes listing pages as JSON at e.g.
``https://www.reddit.com/r/vibecoding/hot.json``. This needs no credentials,
only a well-formed ``User-Agent``. Listings page via an ``after`` token and
top out around ~1000 items, which is fine for recent-activity analysis.
"""

from __future__ import annotations

import time
from typing import Any

import httpx

from .. import config
from .normalize import normalize_post

_BASE = "https://www.reddit.com/r/{subreddit}/{sort}.json"


class RedditBlockedError(RuntimeError):
    """Raised when Reddit persistently refuses the request (403/429).

    Common on datacenter/cloud IPs. The caller can fall back to the Arctic
    Shift source or retry from a residential network.
    """


def fetch_recent(
    sort: str = "hot",
    limit: int = 100,
    time_filter: str = "all",
    subreddit: str | None = None,
) -> list[dict[str, Any]]:
    """Return up to ``limit`` recent posts via the public JSON endpoint."""
    subreddit = subreddit or config.SUBREDDIT
    url = _BASE.format(subreddit=subreddit, sort=sort)
    headers = {"User-Agent": config.USER_AGENT}

    posts: list[dict[str, Any]] = []
    after: str | None = None

    with httpx.Client(timeout=config.REQUEST_TIMEOUT, headers=headers) as client:
        while len(posts) < limit:
            page_size = min(100, limit - len(posts))
            params: dict[str, Any] = {"limit": page_size, "raw_json": 1}
            if sort in ("top", "controversial"):
                params["t"] = time_filter
            if after:
                params["after"] = after

            data = _get_with_retry(client, url, params)
            children = data.get("data", {}).get("children", [])
            if not children:
                break

            for child in children:
                raw = child.get("data", {})
                posts.append(normalize_post(raw, source="reddit_json"))

            after = data.get("data", {}).get("after")
            if not after:
                break
            time.sleep(config.REQUEST_DELAY)

    return posts[:limit]


def _get_with_retry(
    client: httpx.Client, url: str, params: dict[str, Any]
) -> dict[str, Any]:
    """GET with exponential backoff on transient/blocking responses."""
    delay = config.REQUEST_DELAY
    last_status: int | None = None
    for attempt in range(config.MAX_RETRIES):
        resp = client.get(url, params=params)
        last_status = resp.status_code
        if resp.status_code == 200:
            return resp.json()
        if resp.status_code in (403, 429, 500, 502, 503):
            time.sleep(delay)
            delay *= 2
            continue
        resp.raise_for_status()
    raise RedditBlockedError(
        f"Reddit public JSON kept returning HTTP {last_status} after "
        f"{config.MAX_RETRIES} attempts. Reddit serves an HTML bot-block page "
        f"instead of JSON to many networks regardless of User-Agent. "
        f"Use --source arctic instead."
    )
