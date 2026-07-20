"""LLM analysis package: provider factory + LangGraph orchestration.

All LLM calls go through LangChain chat-model abstractions, so the same
graph runs on Claude or GPT depending on ``--provider``. The public entry
point is :func:`analyze`, which builds and invokes the LangGraph.
"""

from __future__ import annotations

from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel

from .. import config


def make_chat_model(
    provider: str, model: str | None = None, temperature: float = 0.2
) -> BaseChatModel:
    """Return a LangChain chat model for the given provider.

    Importing the provider packages lazily keeps startup cheap and means a
    missing optional dependency only errors when that provider is chosen.
    """
    config.require_api_key(provider)
    model = model or config.DEFAULT_MODELS[provider]

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model=model, temperature=temperature)
    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=model, temperature=temperature)
    raise ValueError(
        f"Unknown provider {provider!r}. Choose one of {config.VALID_PROVIDERS}."
    )


def analyze(
    posts: list[dict[str, Any]],
    provider: str | None = None,
    model: str | None = None,
) -> dict[str, Any]:
    """Run the two-pass annotation pipeline.

    Returns ``{"cards": [...], "analyses": [...]}`` — pass-1 Incident Cards
    and the pass-2 analysis for each extracted incident.
    """
    from .graph import run_analysis

    return run_analysis(posts, provider=provider, model=model)


__all__ = ["make_chat_model", "analyze"]
