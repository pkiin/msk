"""Assemble a human-readable markdown report from stats + LLM results."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from . import config


def _df_to_md(df: pd.DataFrame) -> str:
    if df is None or df.empty:
        return "_(no data)_"
    try:
        return df.to_markdown(index=False)
    except ImportError:
        # tabulate not installed -> fall back to a simple CSV-ish block.
        return "```\n" + df.to_csv(index=False) + "```"


def build_report(
    tables: dict[str, pd.DataFrame],
    llm: dict[str, Any],
    meta: dict[str, Any],
) -> str:
    """Return the full markdown report as a string."""
    lines: list[str] = []
    lines.append("# r/vibecoding 분석 리포트")
    lines.append("")
    lines.append(
        f"- 소스: `{meta.get('source')}` · 정렬: `{meta.get('sort')}` · "
        f"수집 수: {meta.get('count')}"
    )
    lines.append(
        f"- LLM: `{meta.get('provider')}` / `{meta.get('model')}`"
    )
    lines.append("")

    lines.append("## 요약 지표")
    lines.append(_df_to_md(tables.get("summary", pd.DataFrame())))
    lines.append("")

    lines.append("## 상위 게시물 (score)")
    lines.append(_df_to_md(tables.get("top_by_score", pd.DataFrame())))
    lines.append("")

    lines.append("## 상위 게시물 (댓글 수)")
    lines.append(_df_to_md(tables.get("top_by_comments", pd.DataFrame())))
    lines.append("")

    lines.append("## 플레어 분포")
    lines.append(_df_to_md(tables.get("flair_distribution", pd.DataFrame())))
    lines.append("")

    lines.append("## 키워드 빈도")
    lines.append(_df_to_md(tables.get("keyword_frequency", pd.DataFrame())))
    lines.append("")

    # --- LLM qualitative section ---
    lines.append("## 주제 클러스터 (LLM)")
    topics = llm.get("topics") or []
    if topics:
        for t in topics:
            lines.append(f"### {t.get('name', '')}")
            if t.get("description"):
                lines.append(t["description"])
            examples = t.get("example_titles") or []
            for ex in examples:
                lines.append(f"- {ex}")
            lines.append("")
    else:
        lines.append("_(no LLM analysis)_")
        lines.append("")

    lines.append("## 반복되는 질문·페인포인트 (LLM)")
    pains = llm.get("pain_points") or []
    if pains:
        for p in pains:
            lines.append(f"- **{p.get('issue', '')}** ({p.get('frequency', '')})")
    else:
        lines.append("_(none)_")
    lines.append("")

    lines.append("## 감성 요약 (LLM)")
    lines.append(llm.get("overall_sentiment") or "_(none)_")
    lines.append("")

    lines.append("## 종합 요약 (LLM)")
    lines.append(llm.get("summary") or "_(none)_")
    lines.append("")

    return "\n".join(lines)


def save_report(text: str, name: str = "report") -> Path:
    config.ensure_data_dirs()
    path = config.PROCESSED_DIR / f"{name}.md"
    path.write_text(text, encoding="utf-8")
    return path
