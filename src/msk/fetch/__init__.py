"""Fetch routing: pick a source and return normalized posts.

Two unauthenticated sources are supported:

* ``json``   — Reddit's public JSON endpoint, for recent posts.
* ``arctic`` — Arctic Shift archive, for historical bulk pulls.

Both return the common schema from :mod:`msk.fetch.normalize`, so callers
downstream never branch on the source.
"""

from __future__ import annotations

from typing import Any

from . import arctic_shift, reddit_json
from .normalize import dedupe

VALID_SOURCES = ("json", "arctic")


def fetch_posts(
    source: str = "json",
    *,
    sort: str = "hot",
    limit: int = 100,
    time_filter: str = "all",
    after: str | int | None = None,
    before: str | int | None = None,
    query: str | None = None,
    subreddit: str | None = None,
    oldest_first: bool = False,
    with_comments: bool = False,
    comments_per_post: int = 60,
    min_comments: int = 1,
) -> list[dict[str, Any]]:
    """Fetch normalized posts from the chosen source.

    ``json`` uses ``sort``/``time_filter``; ``arctic`` uses
    ``after``/``before``/``query`` for date-ranged historical search and
    defaults to newest-first (flip with ``oldest_first``).
    """
    if source == "json":
        posts = reddit_json.fetch_recent(
            sort=sort, limit=limit, time_filter=time_filter, subreddit=subreddit
        )
    elif source == "arctic":
        posts = arctic_shift.fetch_historical(
            limit=limit,
            after=after,
            before=before,
            query=query,
            subreddit=subreddit,
            newest_first=not oldest_first,
        )
    else:
        raise ValueError(
            f"Unknown source {source!r}. Choose one of {VALID_SOURCES}."
        )
    posts = dedupe(posts)
    if with_comments:
        posts = arctic_shift.attach_comments(
            posts, per_post=comments_per_post, min_comments=min_comments
        )
    return posts


__all__ = ["fetch_posts", "VALID_SOURCES", "reddit_json", "arctic_shift"]
