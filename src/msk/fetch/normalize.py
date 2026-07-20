"""Normalize posts from different sources into one common schema.

Both the public Reddit JSON endpoint and Arctic Shift return submission
objects with overlapping-but-different field names. Everything downstream
(storage, stats, LLM) consumes the normalized dict shape defined here, so
adding or swapping a source only touches this module.
"""

from __future__ import annotations

from typing import Any

# The canonical fields every normalized post carries.
POST_FIELDS = (
    "id",
    "title",
    "selftext",
    "score",
    "upvote_ratio",
    "num_comments",
    "created_utc",
    "author",
    "url",
    "permalink",
    "link_flair_text",
    "over_18",
    "source",
)


def _permalink(raw: dict[str, Any]) -> str:
    permalink = raw.get("permalink") or ""
    if permalink and permalink.startswith("/"):
        return f"https://www.reddit.com{permalink}"
    return permalink


def normalize_post(raw: dict[str, Any], source: str) -> dict[str, Any]:
    """Map a raw submission dict (from either source) to the common schema."""
    return {
        "id": raw.get("id", ""),
        "title": raw.get("title", "") or "",
        "selftext": raw.get("selftext", "") or "",
        "score": raw.get("score"),
        "upvote_ratio": raw.get("upvote_ratio"),
        "num_comments": raw.get("num_comments"),
        "created_utc": raw.get("created_utc"),
        "author": raw.get("author"),
        "url": raw.get("url", "") or "",
        "permalink": _permalink(raw),
        "link_flair_text": raw.get("link_flair_text"),
        "over_18": bool(raw.get("over_18", False)),
        "source": source,
    }


def normalize_comment(raw: dict[str, Any]) -> dict[str, Any]:
    """Map a raw comment dict to a compact schema.

    ``is_submitter`` is preserved because the annotation prompts depend on
    telling the original author's confirmations apart from other commenters'
    unverified hypotheses.
    """
    return {
        "id": raw.get("id", ""),
        "body": raw.get("body", "") or "",
        "author": raw.get("author"),
        "score": raw.get("score"),
        "created_utc": raw.get("created_utc"),
        "parent_id": raw.get("parent_id"),
        "is_submitter": bool(raw.get("is_submitter", False)),
    }


def dedupe(posts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Drop duplicate posts by id, preserving first-seen order."""
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for post in posts:
        pid = post.get("id") or ""
        if pid and pid in seen:
            continue
        if pid:
            seen.add(pid)
        out.append(post)
    return out
