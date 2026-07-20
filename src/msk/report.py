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

    lines.extend(_incident_section(llm))
    return "\n".join(lines)


def _incident_section(llm: dict[str, Any]) -> list[str]:
    """Summarize the two-pass annotation output.

    The CSV/JSONL exports are the real deliverable; this is a readable
    overview that keeps evidence status visible rather than flattening
    confirmed causes together with community guesses.
    """
    lines: list[str] = ["## 인시던트 주석 결과 (2-pass LLM)"]
    cards = llm.get("cards") or []
    analyses = llm.get("analyses") or []

    if not cards:
        lines += ["_(no annotation run)_", ""]
        return lines

    threads_with = sum(1 for c in cards if c.get("incidents"))
    lines += [
        f"- 주석된 스레드: {len(cards)}개 (인시던트 보유: {threads_with}개)",
        f"- 추출된 인시던트: {len(analyses)}건",
        "",
    ]

    # Root-cause status distribution — how much is actually confirmed.
    status_counts: dict[str, int] = {}
    for item in analyses:
        st = ((item.get("incident") or {}).get("root_cause") or {}).get(
            "status", "unknown"
        )
        status_counts[st] = status_counts.get(st, 0) + 1
    if status_counts:
        lines.append("### 근본원인 확실성 분포")
        for st, n in sorted(status_counts.items(), key=lambda kv: -kv[1]):
            lines.append(f"- `{st}`: {n}건")
        lines.append("")

    # Recurring knowledge gaps across incidents.
    concept_counts: dict[str, int] = {}
    for item in analyses:
        for gap in (item.get("analysis") or {}).get("knowledge_gaps") or []:
            c = gap.get("concept")
            if c:
                concept_counts[c] = concept_counts.get(c, 0) + 1
    if concept_counts:
        lines.append("### 반복되는 지식 격차 (상위 15)")
        for c, n in sorted(concept_counts.items(), key=lambda kv: -kv[1])[:15]:
            lines.append(f"- {c} ({n})")
        lines.append("")

    # Highest-risk incidents by summed risk dimensions.
    scored = []
    for item in analyses:
        risk = (item.get("analysis") or {}).get("risk") or {}
        total = sum(v for v in risk.values() if isinstance(v, int))
        scored.append((total, item))
    scored.sort(key=lambda t: -t[0])

    if scored:
        lines.append("### 고위험 인시던트 (상위 10)")
        lines.append("| incident_id | risk합 | 심각도 | 비가역성 | 근본원인 상태 |")
        lines.append("|:---|---:|---:|---:|:---|")
        for total, item in scored[:10]:
            risk = (item.get("analysis") or {}).get("risk") or {}
            st = ((item.get("incident") or {}).get("root_cause") or {}).get("status")
            lines.append(
                f"| {item.get('incident_id')} | {total} | "
                f"{risk.get('severity')} | {risk.get('irreversibility')} | {st} |"
            )
        lines.append("")

    lines += [
        "> 상세 데이터: `incidents.csv`, `threads.csv`, `oversight_concepts.csv`, "
        "`evidence.jsonl`, `benchmark_cases.jsonl`",
        "",
    ]
    return lines


def save_report(text: str, name: str = "report") -> Path:
    config.ensure_data_dirs()
    path = config.PROCESSED_DIR / f"{name}.md"
    path.write_text(text, encoding="utf-8")
    return path
