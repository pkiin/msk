"""Write the annotation results out as the five analysis files.

    threads.csv             one row per annotated thread
    incidents.csv           one row per incident (the analysis-ready table)
    evidence.jsonl          verbatim evidence spans, kept separate from
                            interpretation so claims stay auditable
    oversight_concepts.csv  one row per oversight concept
    benchmark_cases.jsonl   full card + analysis per incident

Flattening list fields into CSV cells is lossy by nature, so the JSONL files
keep the complete structures; the CSVs are the convenience views.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from . import config

# Multi-valued fields are joined with this separator in CSV cells.
SEP = " | "

INCIDENT_COLUMNS = [
    "incident_id",
    "thread_id",
    "project_stage",
    "user_experience",
    "user_goal",
    "delegated_task",
    "agent_autonomous_decision",
    "affected_component",
    "trigger",
    "symptom",
    "root_cause",
    "root_cause_status",
    "consequence",
    "recovery_attempt",
    "outcome",
    "failure_mechanism",
    "delegation_mechanism",
    "agency_breakdown",
    "knowledge_gap_type",
    "missing_concept",
    "required_knowledge_level",
    "safe_first_action",
    "escalation_condition",
    "intervention_timing",
    "intervention_mechanism",
    "severity",
    "blast_radius",
    "irreversibility",
    "observability",
    "confidence",
]


def _join(values: Any) -> str | None:
    """Flatten a list into one CSV cell, preserving null-vs-empty."""
    if values is None:
        return None
    if isinstance(values, str):
        return values or None
    if isinstance(values, (list, tuple)):
        items = [str(v).strip() for v in values if v is not None and str(v).strip()]
        return SEP.join(items) if items else None
    return str(values)


def build_threads_table(cards: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for card in cards:
        post = card.get("_post") or {}
        exp = card.get("author_experience") or {}
        ctx = card.get("project_context") or {}
        rows.append(
            {
                "thread_id": card.get("thread_id"),
                "title": post.get("title"),
                "permalink": post.get("permalink"),
                "score": post.get("score"),
                "num_comments": post.get("num_comments"),
                "num_comments_fetched": post.get("num_comments_fetched"),
                "created_utc": post.get("created_utc"),
                "thread_summary": card.get("thread_summary"),
                "author_experience": exp.get("value"),
                "author_experience_confidence": exp.get("confidence"),
                "author_experience_evidence": exp.get("evidence"),
                "project_type": ctx.get("project_type"),
                "project_stage": ctx.get("project_stage"),
                "tools": _join(ctx.get("tools")),
                "technical_stack": _join(ctx.get("technical_stack")),
                "stakes": ctx.get("stakes"),
                "num_incidents": len(card.get("incidents") or []),
            }
        )
    return pd.DataFrame(rows)


def build_incidents_table(analyses: list[dict[str, Any]]) -> pd.DataFrame:
    """One row per incident, using the agreed column list."""
    rows = []
    for item in analyses:
        inc = item.get("incident") or {}
        card = item.get("card") or {}
        an = item.get("analysis") or {}
        ctx = card.get("project_context") or {}
        exp = card.get("author_experience") or {}
        root = inc.get("root_cause") or {}
        risk = an.get("risk") or {}
        intervention = an.get("recommended_intervention") or {}
        gaps = an.get("knowledge_gaps") or []
        oversight = an.get("minimum_oversight_knowledge") or []

        rows.append(
            {
                "incident_id": inc.get("incident_id"),
                "thread_id": item.get("thread_id"),
                "project_stage": ctx.get("project_stage"),
                "user_experience": exp.get("value"),
                "user_goal": inc.get("user_goal"),
                "delegated_task": _join(inc.get("explicit_requests")),
                "agent_autonomous_decision": _join(inc.get("agent_initiated_decisions")),
                "affected_component": _join(inc.get("affected_components")),
                "trigger": inc.get("trigger"),
                "symptom": _join(inc.get("observed_symptoms")),
                "root_cause": root.get("value"),
                "root_cause_status": root.get("status"),
                "consequence": _join(inc.get("reported_consequences")),
                "recovery_attempt": _join(inc.get("recovery_attempts")),
                "outcome": inc.get("outcome"),
                "failure_mechanism": _join(an.get("failure_mechanisms")),
                "delegation_mechanism": _join(an.get("delegation_mechanisms")),
                "agency_breakdown": _join(an.get("agency_breakdown")),
                "knowledge_gap_type": _join([g.get("type") for g in gaps]),
                "missing_concept": _join([g.get("concept") for g in gaps]),
                "required_knowledge_level": _join(
                    [o.get("required_level") for o in oversight]
                ),
                "safe_first_action": _join(
                    [o.get("safe_first_action") for o in oversight]
                ),
                "escalation_condition": _join(
                    [o.get("escalation_condition") for o in oversight]
                ),
                "intervention_timing": _join(intervention.get("timing")),
                "intervention_mechanism": _join(intervention.get("mechanism")),
                "severity": risk.get("severity"),
                "blast_radius": risk.get("blast_radius"),
                "irreversibility": risk.get("irreversibility"),
                # Schema names this low_observability; the table column is
                # `observability`. Same rating, 0-3, higher = less observable.
                "observability": risk.get("low_observability"),
                "confidence": an.get("analytical_confidence"),
            }
        )
    df = pd.DataFrame(rows)
    return df.reindex(columns=INCIDENT_COLUMNS) if not df.empty else pd.DataFrame(
        columns=INCIDENT_COLUMNS
    )


def build_oversight_table(analyses: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for item in analyses:
        an = item.get("analysis") or {}
        for concept in an.get("minimum_oversight_knowledge") or []:
            rows.append(
                {
                    "incident_id": item.get("incident_id"),
                    "thread_id": item.get("thread_id"),
                    "concept": concept.get("concept"),
                    "required_level": concept.get("required_level"),
                    "why_required": concept.get("why_required"),
                    "recognition_cue": concept.get("recognition_cue"),
                    "verification_action": concept.get("verification_action"),
                    "safe_first_action": concept.get("safe_first_action"),
                    "escalation_condition": concept.get("escalation_condition"),
                    "implementation_details_not_required": _join(
                        concept.get("implementation_details_not_required")
                    ),
                }
            )
    return pd.DataFrame(rows)


def build_evidence_records(cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Verbatim spans only — the audit trail behind every incident."""
    records = []
    for card in cards:
        for inc in card.get("incidents") or []:
            root = inc.get("root_cause") or {}
            records.append(
                {
                    "thread_id": card.get("thread_id"),
                    "incident_id": inc.get("incident_id"),
                    "permalink": (card.get("_post") or {}).get("permalink"),
                    "evidence_spans": inc.get("evidence_spans") or [],
                    "timeline": inc.get("timeline") or [],
                    "root_cause_evidence": root.get("evidence"),
                    "root_cause_status": root.get("status"),
                    "unresolved_questions": inc.get("unresolved_questions") or [],
                }
            )
    return records


def build_benchmark_cases(analyses: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Full card + analysis per incident, for downstream benchmark use."""
    cases = []
    for item in analyses:
        card = dict(item.get("card") or {})
        post = card.pop("_post", {}) or {}
        card.pop("incidents", None)  # the specific incident is carried below
        cases.append(
            {
                "thread_id": item.get("thread_id"),
                "incident_id": item.get("incident_id"),
                "permalink": post.get("permalink"),
                "title": post.get("title"),
                "thread_context": card,
                "incident": item.get("incident"),
                "analysis": item.get("analysis"),
            }
        )
    return cases


def _write_jsonl(records: list[dict[str, Any]], path: Path) -> Path:
    with path.open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return path


def export_all(result: dict[str, Any]) -> dict[str, Path]:
    """Write all five files and return their paths keyed by name."""
    config.ensure_data_dirs()
    cards = result.get("cards") or []
    analyses = result.get("analyses") or []
    out = config.PROCESSED_DIR

    paths: dict[str, Path] = {}

    threads = build_threads_table(cards)
    paths["threads.csv"] = out / "threads.csv"
    threads.to_csv(paths["threads.csv"], index=False)

    incidents = build_incidents_table(analyses)
    paths["incidents.csv"] = out / "incidents.csv"
    incidents.to_csv(paths["incidents.csv"], index=False)

    oversight = build_oversight_table(analyses)
    paths["oversight_concepts.csv"] = out / "oversight_concepts.csv"
    oversight.to_csv(paths["oversight_concepts.csv"], index=False)

    paths["evidence.jsonl"] = _write_jsonl(
        build_evidence_records(cards), out / "evidence.jsonl"
    )
    paths["benchmark_cases.jsonl"] = _write_jsonl(
        build_benchmark_cases(analyses), out / "benchmark_cases.jsonl"
    )
    return paths
