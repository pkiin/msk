"""Pydantic schemas for structured LLM output.

These are shared across providers: LangChain's ``with_structured_output``
enforces them whether the underlying model is Claude or GPT, so parsing is
uniform regardless of ``--provider``.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class Topic(BaseModel):
    name: str = Field(description="Short topic/theme label")
    description: str = Field(description="One-sentence description of the theme")
    example_titles: list[str] = Field(
        default_factory=list,
        description="A few representative post titles for this topic",
    )


class PainPoint(BaseModel):
    issue: str = Field(description="A recurring question or pain point")
    frequency: str = Field(
        description="Rough prevalence: 'high', 'medium' or 'low'"
    )


class ChunkAnalysis(BaseModel):
    """Per-chunk extraction produced during the map step."""

    topics: list[Topic] = Field(default_factory=list)
    pain_points: list[PainPoint] = Field(default_factory=list)
    sentiment: str = Field(
        default="",
        description="Overall sentiment of this chunk in 1-2 sentences",
    )


class FinalAnalysis(BaseModel):
    """Synthesized analysis across all chunks (the reduce step)."""

    topics: list[Topic] = Field(default_factory=list)
    pain_points: list[PainPoint] = Field(default_factory=list)
    overall_sentiment: str = Field(
        default="",
        description="Community-wide sentiment summary",
    )
    summary: str = Field(
        default="",
        description="A few-paragraph narrative summary of the subreddit",
    )
