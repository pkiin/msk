"""Estimate LLM token usage and cost before spending money.

The point of the split fetch/analyze workflow is to see how much data was
collected — and roughly what annotating it will cost — before running the
paid passes. Pass-1 input is measured exactly (the prompts exist once the
threads are fetched); pass-1 output and all of pass 2 are projected from the
assumptions in :mod:`msk.config`, because incident count is unknown until
pass 1 actually runs.

All dollar figures are estimates from an editable local price table. Treat
them as a rough guide, not a quote.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from . import config
from .llm.prompts import ANALYSIS_SYSTEM, build_extraction_prompt


def _encoder(model: str):
    """Return a tiktoken encoder for the model, with a safe fallback."""
    import tiktoken

    try:
        return tiktoken.encoding_for_model(model)
    except Exception:
        # o200k_base covers gpt-4o/4.1; it is close enough for an estimate of
        # any modern model, including Claude (whose exact tokenizer differs).
        return tiktoken.get_encoding("o200k_base")


def _price_for(model: str) -> dict[str, float]:
    return config.PRICING.get(model, config.DEFAULT_PRICE)


@dataclass
class Estimate:
    num_threads: int
    num_threads_with_comments: int
    num_comments: int
    est_incidents: int
    pass1_input_tokens: int
    pass1_output_tokens: int
    pass2_input_tokens: int
    pass2_output_tokens: int
    model: str
    cost_usd: float

    @property
    def total_input_tokens(self) -> int:
        return self.pass1_input_tokens + self.pass2_input_tokens

    @property
    def total_output_tokens(self) -> int:
        return self.pass1_output_tokens + self.pass2_output_tokens


def estimate_cost(posts: list[dict[str, Any]], model: str) -> Estimate:
    """Project token usage and cost for annotating ``posts`` with ``model``."""
    enc = _encoder(model)
    price = _price_for(model)

    # Pass 1: measured exactly — one extraction prompt per thread.
    pass1_input = sum(len(enc.encode(build_extraction_prompt(p))) for p in posts)
    num_threads = len(posts)
    pass1_output = num_threads * config.EST_OUTPUT_TOKENS_PASS1

    # Pass 2: projected from the assumed incidents-per-thread rate.
    est_incidents = round(num_threads * config.EST_INCIDENTS_PER_THREAD)
    pass2_input = est_incidents * config.EST_INPUT_TOKENS_PASS2
    pass2_output = est_incidents * config.EST_OUTPUT_TOKENS_PASS2

    total_in = pass1_input + pass2_input
    total_out = pass1_output + pass2_output
    cost = total_in / 1_000_000 * price["in"] + total_out / 1_000_000 * price["out"]

    with_comments = sum(1 for p in posts if p.get("comments"))
    num_comments = sum(len(p.get("comments") or []) for p in posts)

    return Estimate(
        num_threads=num_threads,
        num_threads_with_comments=with_comments,
        num_comments=num_comments,
        est_incidents=est_incidents,
        pass1_input_tokens=pass1_input,
        pass1_output_tokens=pass1_output,
        pass2_input_tokens=pass2_input,
        pass2_output_tokens=pass2_output,
        model=model,
        cost_usd=cost,
    )


def format_estimate(est: Estimate) -> str:
    """Render a human-readable preview block."""
    known = est.model in config.PRICING
    price_note = "" if known else "  (unknown model → default price table)"
    lines = [
        "─" * 56,
        "  수집 결과",
        f"    스레드            : {est.num_threads}",
        f"    댓글 보유 스레드  : {est.num_threads_with_comments}",
        f"    총 댓글           : {est.num_comments}",
        "",
        f"  LLM 비용 추정 (model={est.model}){price_note}",
        f"    추정 인시던트     : ~{est.est_incidents}"
        f"  (가정: 스레드당 {config.EST_INCIDENTS_PER_THREAD})",
        f"    입력 토큰         : {est.total_input_tokens:,}"
        f"  (pass1 {est.pass1_input_tokens:,} 측정 + pass2 {est.pass2_input_tokens:,} 추정)",
        f"    출력 토큰(추정)   : {est.total_output_tokens:,}",
        f"    예상 비용         : ${est.cost_usd:.3f} USD",
        "─" * 56,
        "  * 비용은 추정치입니다. pass2는 인시던트 수 가정에 의존하며,",
        "    단가는 config.PRICING에서 수정할 수 있습니다.",
    ]
    return "\n".join(lines)
