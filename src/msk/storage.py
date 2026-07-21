"""Persist raw posts and load them back for re-analysis.

Saving raw pulls to ``data/raw`` lets you re-run stats/LLM analysis with
``--from-cache`` instead of re-fetching (which saves rate-limit budget and
makes runs reproducible).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from . import config


def save_raw(
    posts: list[dict[str, Any]],
    source: str,
    sort: str,
    label: str | None = None,
) -> Path:
    """Write posts to ``data/raw/``.

    Without a label the filename is ``vibecoding_<source>_<sort>_<count>.json``.
    With one (e.g. ``2026-06``) it becomes ``vibecoding_<label>.json`` so that
    per-month collections don't overwrite each other.
    """
    config.ensure_data_dirs()
    if label:
        safe = "".join(c if c.isalnum() or c in "-_" else "-" for c in label)
        filename = f"vibecoding_{safe}.json"
    else:
        filename = f"vibecoding_{source}_{sort}_{len(posts)}.json"
    path = config.RAW_DIR / filename
    path.write_text(
        json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return path


def load_raw(path: str | Path | None = None) -> list[dict[str, Any]]:
    """Load posts from a JSON file, or the most recent raw file if omitted."""
    if path is None:
        path = latest_raw()
        if path is None:
            raise FileNotFoundError(
                f"No cached raw files found in {config.RAW_DIR}. "
                f"Run a fetch first (without --from-cache)."
            )
    path = Path(path)
    return json.loads(path.read_text(encoding="utf-8"))


def latest_raw() -> Path | None:
    """Return the most recently modified raw JSON file, if any."""
    config.ensure_data_dirs()
    candidates = sorted(
        config.RAW_DIR.glob("vibecoding_*.json"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return candidates[0] if candidates else None
