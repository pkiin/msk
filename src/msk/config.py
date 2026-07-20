"""Configuration and shared constants for the r/vibecoding pipeline.

Loads secrets from a local ``.env`` file (never committed) and exposes the
tunable parameters for fetching and LLM analysis. No Reddit credentials are
needed — both fetch sources work unauthenticated.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# --- Paths ---------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

# --- Fetch parameters ----------------------------------------------------
SUBREDDIT = "vibecoding"
# Reddit's public JSON endpoint requires an identifiable, non-generic UA.
USER_AGENT = "msk-vibecoding/0.1 (research script)"
REQUEST_TIMEOUT = 30.0  # seconds
REQUEST_DELAY = 2.0  # seconds between paginated requests (be polite)
MAX_RETRIES = 4

VALID_SORTS = ("hot", "top", "new", "rising")
VALID_TIME_FILTERS = ("hour", "day", "week", "month", "year", "all")

# --- LLM parameters ------------------------------------------------------
VALID_PROVIDERS = ("anthropic", "openai")

# Selected with --gpt / --claude (or --provider). OpenAI is the default simply
# because it is the provider currently configured; switch freely.
DEFAULT_PROVIDER = "openai"

# Default models per provider. Override with --model on the CLI.
DEFAULT_MODELS = {
    "anthropic": "claude-opus-4-8",
    "openai": "gpt-4o",
}

# Concurrent LLM calls during the two annotation passes. Raise for speed,
# lower if the provider rate-limits.
LLM_CONCURRENCY = 6

# Comments pulled per thread. Threads are the annotation unit, and commenter
# replies are what let pass 1 separate confirmed causes from hypotheses.
COMMENTS_PER_POST = 60


@dataclass(frozen=True)
class ProviderKey:
    env_var: str
    provider: str


_PROVIDER_KEYS = {
    "anthropic": ProviderKey("ANTHROPIC_API_KEY", "anthropic"),
    "openai": ProviderKey("OPENAI_API_KEY", "openai"),
}


def require_api_key(provider: str) -> str:
    """Return the API key for ``provider`` or raise a clear error.

    Only the selected provider's key is required, so a user analyzing with
    Claude does not need an OpenAI key and vice versa.
    """
    if provider not in _PROVIDER_KEYS:
        raise ValueError(
            f"Unknown provider {provider!r}. Choose one of {VALID_PROVIDERS}."
        )
    key_info = _PROVIDER_KEYS[provider]
    value = os.getenv(key_info.env_var)
    if not value:
        raise RuntimeError(
            f"Missing {key_info.env_var} for --provider {provider}. "
            f"Add it to your .env file (see .env.example)."
        )
    return value


def ensure_data_dirs() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
