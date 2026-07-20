"""Quantitative analysis of collected posts with pandas.

Produces summary metrics, top-post rankings, flair distribution, posting-time
patterns and keyword frequencies. Results are returned as DataFrames and can
be written to CSVs under ``data/processed``.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd

from . import config

# Minimal English stopword set for keyword frequency. Kept inline to avoid an
# extra NLTK-style dependency for such a small need.
_STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "if", "then", "so", "to", "of",
    "in", "on", "for", "with", "at", "by", "from", "up", "about", "into",
    "is", "are", "was", "were", "be", "been", "being", "am", "do", "does",
    "did", "have", "has", "had", "i", "you", "he", "she", "it", "we", "they",
    "me", "him", "her", "us", "them", "my", "your", "his", "its", "our",
    "their", "this", "that", "these", "those", "as", "not", "no", "yes",
    "can", "will", "just", "get", "got", "any", "all", "some", "how", "what",
    "when", "why", "who", "which", "there", "here", "out", "more", "one",
    "like", "im", " im", "dont", "cant", "vibecoding", "vibe", "coding",
}

_WORD_RE = re.compile(r"[a-zA-Z][a-zA-Z'+-]{2,}")


def to_dataframe(posts: list[dict[str, Any]]) -> pd.DataFrame:
    """Build a typed DataFrame with derived time columns."""
    df = pd.DataFrame(posts)
    if df.empty:
        return df
    for col in ("score", "num_comments", "upvote_ratio", "created_utc"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    if "created_utc" in df.columns:
        dt = pd.to_datetime(df["created_utc"], unit="s", utc=True, errors="coerce")
        df["created_dt"] = dt
        df["hour"] = dt.dt.hour
        df["weekday"] = dt.dt.day_name()
    return df


def summary_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """One-row-per-metric summary table."""
    if df.empty:
        return pd.DataFrame(columns=["metric", "value"])
    rows: list[tuple[str, Any]] = [("num_posts", len(df))]
    for col in ("score", "num_comments", "upvote_ratio"):
        if col in df.columns and df[col].notna().any():
            rows.append((f"{col}_mean", round(float(df[col].mean()), 2)))
            rows.append((f"{col}_median", round(float(df[col].median()), 2)))
            rows.append((f"{col}_max", round(float(df[col].max()), 2)))
    return pd.DataFrame(rows, columns=["metric", "value"])


def top_posts(df: pd.DataFrame, by: str = "score", n: int = 10) -> pd.DataFrame:
    """Top ``n`` posts ranked by ``score`` or ``num_comments``."""
    if df.empty or by not in df.columns:
        return pd.DataFrame()
    cols = [c for c in ("title", "score", "num_comments", "permalink") if c in df.columns]
    return df.sort_values(by, ascending=False).head(n)[cols].reset_index(drop=True)


def flair_distribution(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "link_flair_text" not in df.columns:
        return pd.DataFrame(columns=["flair", "count"])
    counts = df["link_flair_text"].fillna("(none)").value_counts()
    return counts.reset_index().set_axis(["flair", "count"], axis=1)


def time_patterns(df: pd.DataFrame) -> pd.DataFrame:
    """Posts-per-hour-of-day distribution (UTC)."""
    if df.empty or "hour" not in df.columns:
        return pd.DataFrame(columns=["hour", "count"])
    counts = df["hour"].value_counts().sort_index()
    return counts.reset_index().set_axis(["hour", "count"], axis=1)


def keyword_frequency(df: pd.DataFrame, n: int = 30) -> pd.DataFrame:
    """Top ``n`` non-stopword tokens across titles and bodies."""
    if df.empty:
        return pd.DataFrame(columns=["keyword", "count"])
    counter: Counter[str] = Counter()
    for _, row in df.iterrows():
        text = f"{row.get('title', '')} {row.get('selftext', '')}".lower()
        for token in _WORD_RE.findall(text):
            if token not in _STOPWORDS:
                counter[token] += 1
    return pd.DataFrame(counter.most_common(n), columns=["keyword", "count"])


def run_all(posts: list[dict[str, Any]]) -> dict[str, pd.DataFrame]:
    """Compute every table and return them keyed by name."""
    df = to_dataframe(posts)
    return {
        "summary": summary_metrics(df),
        "top_by_score": top_posts(df, by="score"),
        "top_by_comments": top_posts(df, by="num_comments"),
        "flair_distribution": flair_distribution(df),
        "time_patterns": time_patterns(df),
        "keyword_frequency": keyword_frequency(df),
    }


def save_tables(tables: dict[str, pd.DataFrame]) -> list[Path]:
    """Write each table to ``data/processed/<name>.csv``."""
    config.ensure_data_dirs()
    written: list[Path] = []
    for name, table in tables.items():
        path = config.PROCESSED_DIR / f"{name}.csv"
        table.to_csv(path, index=False)
        written.append(path)
    return written
