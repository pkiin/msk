"""LangGraph state graph for two-pass qualitative incident annotation.

Flow:  extract (pass 1, per thread) -> analyze (pass 2, per incident)

Pass 1 turns each thread into an evidence-only Incident Card. Pass 2 takes
each extracted incident *on its own* — it never sees the raw thread, which is
what keeps it from adding events the evidence pass did not record.

Both passes run through LangChain's ``.batch()`` so threads and incidents are
processed concurrently rather than one at a time.
"""

from __future__ import annotations

from typing import Any, TypedDict

from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.graph import END, START, StateGraph

from .. import config
from . import make_chat_model
from .prompts import build_analysis_prompt, build_extraction_prompt
from .schemas import IncidentAnalysis, IncidentCard


class AnalysisState(TypedDict, total=False):
    posts: list[dict[str, Any]]
    provider: str
    model: str | None
    cards: list[dict[str, Any]]
    analyses: list[dict[str, Any]]


def _model_for(state: AnalysisState) -> BaseChatModel:
    return make_chat_model(
        provider=state.get("provider", config.DEFAULT_PROVIDER),
        model=state.get("model"),
    )


def _batch(model: Any, prompts: list[str]) -> list[Any]:
    """Run prompts concurrently, tolerating individual failures."""
    if not prompts:
        return []
    return model.batch(
        prompts,
        config={"max_concurrency": config.LLM_CONCURRENCY},
        return_exceptions=True,
    )


def _extract_node(state: AnalysisState) -> AnalysisState:
    """Pass 1: thread -> Incident Card (evidence only)."""
    model = _model_for(state).with_structured_output(IncidentCard)
    posts = state["posts"]
    prompts = [build_extraction_prompt(p) for p in posts]
    results = _batch(model, prompts)

    cards: list[dict[str, Any]] = []
    for post, result in zip(posts, results):
        if isinstance(result, Exception) or result is None:
            continue
        card = result.model_dump()
        # Anchor the card to the real thread; the model can drift on ids.
        card["thread_id"] = post.get("id", "") or card.get("thread_id", "")
        card["_post"] = {
            "title": post.get("title"),
            "permalink": post.get("permalink"),
            "score": post.get("score"),
            "num_comments": post.get("num_comments"),
            "created_utc": post.get("created_utc"),
            "num_comments_fetched": len(post.get("comments") or []),
        }
        # Give every incident a stable, thread-scoped id.
        for i, inc in enumerate(card.get("incidents") or [], start=1):
            if not inc.get("incident_id"):
                inc["incident_id"] = f"{card['thread_id']}-{i}"
        cards.append(card)
    return {"cards": cards}


def _analyze_node(state: AnalysisState) -> AnalysisState:
    """Pass 2: each Incident Card entry -> analysis, incident by incident."""
    model = _model_for(state).with_structured_output(IncidentAnalysis)

    pairs: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for card in state["cards"]:
        for incident in card.get("incidents") or []:
            pairs.append((card, incident))

    prompts = [build_analysis_prompt(inc, card) for card, inc in pairs]
    results = _batch(model, prompts)

    analyses: list[dict[str, Any]] = []
    for (card, incident), result in zip(pairs, results):
        if isinstance(result, Exception) or result is None:
            continue
        analyses.append(
            {
                "thread_id": card.get("thread_id"),
                "incident_id": incident.get("incident_id"),
                "incident": incident,
                "card": card,
                "analysis": result.model_dump(),
            }
        )
    return {"analyses": analyses}


def build_graph() -> Any:
    """Compile and return the two-pass annotation graph."""
    graph = StateGraph(AnalysisState)
    graph.add_node("extract", _extract_node)
    graph.add_node("analyze", _analyze_node)
    graph.add_edge(START, "extract")
    graph.add_edge("extract", "analyze")
    graph.add_edge("analyze", END)
    return graph.compile()


def run_analysis(
    posts: list[dict[str, Any]],
    provider: str | None = None,
    model: str | None = None,
) -> dict[str, Any]:
    """Annotate threads and return ``{"cards": [...], "analyses": [...]}``."""
    if not posts:
        return {"cards": [], "analyses": []}
    app = build_graph()
    state: AnalysisState = {
        "posts": posts,
        "provider": provider or config.DEFAULT_PROVIDER,
        "model": model,
    }
    result = app.invoke(state)
    return {
        "cards": result.get("cards", []),
        "analyses": result.get("analyses", []),
    }
