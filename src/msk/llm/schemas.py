"""Pydantic schemas for the two-pass annotation pipeline.

These mirror the two JSON contracts exactly. They are enforced through
LangChain's ``with_structured_output``, so the same shapes come back from
Claude or GPT.

Optional fields default to ``None`` to honour the extraction rule "use null
when information is absent" — an absent value must stay distinguishable from
an empty string the model invented to fill a slot.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

# --- Pass 1: evidence extraction (Incident Card) -------------------------

ExperienceValue = Literal["non-programmer", "novice", "intermediate", "unknown"]
Confidence = Literal["high", "medium", "low"]
ProjectStage = Literal[
    "ideation", "prototype", "integration", "deployment",
    "operation", "maintenance", "recovery", "unknown",
]
Stakes = Literal["personal", "public", "commercial", "sensitive-data", "unknown"]
RootCauseStatus = Literal[
    "confirmed", "supported", "community_hypothesis",
    "analyst_inference", "unknown",
]


class AuthorExperience(BaseModel):
    value: ExperienceValue = "unknown"
    evidence: str | None = None
    confidence: Confidence = "low"


class ProjectContext(BaseModel):
    project_type: str | None = None
    project_stage: ProjectStage = "unknown"
    tools: list[str] = Field(default_factory=list)
    technical_stack: list[str] = Field(default_factory=list)
    stakes: Stakes = "unknown"


class RootCause(BaseModel):
    value: str | None = None
    status: RootCauseStatus = "unknown"
    evidence: str | None = None


class Incident(BaseModel):
    incident_id: str = Field(description="Stable id, e.g. <thread_id>-1")
    initial_state: str | None = None
    user_goal: str | None = None
    explicit_requests: list[str] = Field(default_factory=list)
    reported_agent_actions: list[str] = Field(default_factory=list)
    agent_initiated_decisions: list[str] = Field(default_factory=list)
    affected_components: list[str] = Field(default_factory=list)
    user_verification_actions: list[str] = Field(default_factory=list)
    trigger: str | None = None
    observed_symptoms: list[str] = Field(default_factory=list)
    reported_consequences: list[str] = Field(default_factory=list)
    user_interpretation: str | None = None
    recovery_attempts: list[str] = Field(default_factory=list)
    outcome: str | None = None
    root_cause: RootCause = Field(default_factory=RootCause)
    timeline: list[str] = Field(default_factory=list)
    unresolved_questions: list[str] = Field(default_factory=list)
    evidence_spans: list[str] = Field(
        default_factory=list,
        description="Verbatim excerpts from the thread supporting this incident",
    )


class IncidentCard(BaseModel):
    """Pass-1 output: observable evidence only, no interpretation."""

    thread_id: str = ""
    thread_summary: str = ""
    author_experience: AuthorExperience = Field(default_factory=AuthorExperience)
    project_context: ProjectContext = Field(default_factory=ProjectContext)
    incidents: list[Incident] = Field(default_factory=list)


# --- Pass 2: analysis ----------------------------------------------------

KnowledgeGapType = Literal[
    "concept_absence", "misconception", "procedural_gap", "metacognitive_gap"
]
RequiredLevel = Literal["awareness", "supervisory", "intervention", "implementation"]
InterventionTiming = Literal[
    "pre-action", "immediate post-action", "end-of-session",
    "on-demand", "incident-time",
]


class KnowledgeGap(BaseModel):
    type: KnowledgeGapType
    concept: str
    evidence: str | None = None
    confidence: Confidence = "low"


class OversightConcept(BaseModel):
    concept: str
    required_level: RequiredLevel = "awareness"
    why_required: str | None = None
    recognition_cue: str | None = None
    verification_action: str | None = None
    safe_first_action: str | None = None
    escalation_condition: str | None = None
    implementation_details_not_required: list[str] = Field(default_factory=list)


class RecommendedIntervention(BaseModel):
    timing: list[InterventionTiming] = Field(default_factory=list)
    mechanism: list[str] = Field(default_factory=list)
    content_summary: str | None = None
    reason: str | None = None


class Risk(BaseModel):
    """Each dimension rated independently, 0-3."""

    severity: int = Field(default=0, ge=0, le=3)
    blast_radius: int = Field(default=0, ge=0, le=3)
    irreversibility: int = Field(default=0, ge=0, le=3)
    low_observability: int = Field(default=0, ge=0, le=3)
    urgency: int = Field(default=0, ge=0, le=3)
    human_intervention_need: int = Field(default=0, ge=0, le=3)


class IncidentAnalysis(BaseModel):
    """Pass-2 output: interpretation grounded in one Incident Card."""

    failure_mechanisms: list[str] = Field(default_factory=list)
    delegation_mechanisms: list[str] = Field(default_factory=list)
    agency_breakdown: list[str] = Field(default_factory=list)
    knowledge_gaps: list[KnowledgeGap] = Field(default_factory=list)
    minimum_oversight_knowledge: list[OversightConcept] = Field(default_factory=list)
    recommended_intervention: RecommendedIntervention = Field(
        default_factory=RecommendedIntervention
    )
    risk: Risk = Field(default_factory=Risk)
    analytical_confidence: Confidence = "low"
    alternative_interpretations: list[str] = Field(default_factory=list)
