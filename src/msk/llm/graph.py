"""LangGraph state graph for multi-step qualitative analysis.

Flow:  chunk -> analyze_chunks (map) -> synthesize (reduce)

Each node mutates a shared ``AnalysisState``. The map step extracts topics,
pain points and sentiment per chunk; the reduce step folds those into one
community-wide :class:`FinalAnalysis`. The same graph runs on any provider
because every model call uses LangChain's ``with_structured_output``.
"""

from __future__ import annotations

from typing import Any, TypedDict

from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.graph import END, START, StateGraph

from .. import config
from . import make_chat_model
from .schemas import ChunkAnalysis, FinalAnalysis


class AnalysisState(TypedDict, total=False):
    posts: list[dict[str, Any]]
    provider: str
    model: str | None
    chunks: list[str]
    chunk_analyses: list[dict[str, Any]]
    final: dict[str, Any]


def _format_post(post: dict[str, Any]) -> str:
    title = post.get("title", "") or ""
    body = (post.get("selftext", "") or "").strip()
    flair = post.get("link_flair_text") or ""
    score = post.get("score")
    header = f"- [{flair}] {title}".replace("[] ", "")
    parts = [f"{header} (score={score})"]
    if body:
        # Trim very long bodies so chunks stay within token limits.
        parts.append(f"  {body[:600]}")
    return "\n".join(parts)


def _chunk_node(state: AnalysisState) -> AnalysisState:
    posts = state["posts"]
    size = config.LLM_CHUNK_SIZE
    chunks = []
    for i in range(0, len(posts), size):
        block = "\n".join(_format_post(p) for p in posts[i : i + size])
        chunks.append(block)
    return {"chunks": chunks}


def _model_for(state: AnalysisState) -> BaseChatModel:
    return make_chat_model(
        provider=state.get("provider", "anthropic"), model=state.get("model")
    )


def _analyze_chunks_node(state: AnalysisState) -> AnalysisState:
    model = _model_for(state).with_structured_output(ChunkAnalysis)
    analyses: list[dict[str, Any]] = []
    for idx, chunk in enumerate(state["chunks"], start=1):
        prompt = (
            "You are analyzing posts from the subreddit r/vibecoding "
            "(a community about AI-assisted 'vibe coding'). From the posts "
            "below, extract the main topics/themes, recurring questions or "
            "pain points, and the overall sentiment.\n\n"
            f"Posts (chunk {idx}):\n{chunk}"
        )
        result: ChunkAnalysis = model.invoke(prompt)  # type: ignore[assignment]
        analyses.append(result.model_dump())
    return {"chunk_analyses": analyses}


def _synthesize_node(state: AnalysisState) -> AnalysisState:
    model = _model_for(state).with_structured_output(FinalAnalysis)
    import json

    joined = json.dumps(state["chunk_analyses"], ensure_ascii=False, indent=2)
    prompt = (
        "You are given per-chunk analyses of posts from r/vibecoding. "
        "Merge and deduplicate them into a single community-wide analysis: "
        "consolidate overlapping topics, rank pain points by prevalence, "
        "summarize overall sentiment, and write a short narrative summary of "
        "what this subreddit is about and what its members care about.\n\n"
        f"Per-chunk analyses (JSON):\n{joined}"
    )
    result: FinalAnalysis = model.invoke(prompt)  # type: ignore[assignment]
    return {"final": result.model_dump()}


def build_graph() -> Any:
    """Compile and return the analysis StateGraph."""
    graph = StateGraph(AnalysisState)
    graph.add_node("chunk", _chunk_node)
    graph.add_node("analyze_chunks", _analyze_chunks_node)
    graph.add_node("synthesize", _synthesize_node)
    graph.add_edge(START, "chunk")
    graph.add_edge("chunk", "analyze_chunks")
    graph.add_edge("analyze_chunks", "synthesize")
    graph.add_edge("synthesize", END)
    return graph.compile()


def run_analysis(
    posts: list[dict[str, Any]],
    provider: str = "anthropic",
    model: str | None = None,
) -> dict[str, Any]:
    """Invoke the graph and return the final analysis dict."""
    if not posts:
        return {}
    app = build_graph()
    state: AnalysisState = {"posts": posts, "provider": provider, "model": model}
    result = app.invoke(state)
    return result.get("final", {})
