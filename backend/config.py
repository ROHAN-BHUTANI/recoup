"""
Central configuration. Every value that could plausibly differ between
environments (dev/test/prod) or that is remotely sensitive comes from an
environment variable, never a hardcoded literal. See .env.example for the
full list of names (values are never committed).
"""
from __future__ import annotations

import logging
import os
from dataclasses import dataclass

logger = logging.getLogger("recoup.config")


@dataclass(frozen=True)
class Settings:
    database_url: str
    ai_provider: str          # "fake" (default, no external calls) | "anthropic"
    anthropic_api_key: str | None
    anthropic_model: str
    max_retries: int          # policy engine: max business-level retry attempts
    escalation_amount_threshold: float   # policy engine: auto-escalate above this
    retry_cooldown_seconds: tuple[int, ...]  # backoff schedule, one entry per attempt
    random_seed: int          # synthetic data + evaluation reproducibility
    cors_allowed_origins: tuple[str, ...]  # frontend-integration addition


def load_settings() -> Settings:
    cors_allowed_origins = tuple(
        o.strip().rstrip("/")
        for o in os.environ.get(
            "RECOUP_CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
        ).split(",")
        if o.strip()
    )
    logger.info("CORS allowed origins: %s", cors_allowed_origins)

    return Settings(
        database_url=os.environ.get("DATABASE_URL", "sqlite:///./recoup.db"),
        ai_provider=os.environ.get("RECOUP_AI_PROVIDER", "fake"),
        anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY"),
        anthropic_model=os.environ.get("RECOUP_ANTHROPIC_MODEL", "claude-sonnet-4-6"),
        # [DESIGN PROPOSAL] illustrative defaults from Phase 2 Section N, not
        # derived from any official Razorpay source. Tunable via env vars.
        max_retries=int(os.environ.get("RECOUP_MAX_RETRIES", "3")),
        escalation_amount_threshold=float(
            os.environ.get("RECOUP_ESCALATION_THRESHOLD", "5000.0")
        ),
        retry_cooldown_seconds=(0, 1800, 14400),  # immediate, 30 min, 4 hr
        random_seed=int(os.environ.get("RECOUP_SEED", "42")),
        cors_allowed_origins=cors_allowed_origins,
    )


settings = load_settings()

