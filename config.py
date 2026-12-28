"""config.py — Central configuration for GATE 2027 CSE Personal Teacher Bot."""

import logging
import os


def _env_bool(key: str, default: bool = True) -> bool:
    return os.environ.get(key, "true" if default else "false").strip().lower() in ("1", "true", "yes", "on")


# ── Telegram Credentials ──────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN: str = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID: str = os.environ.get("TELEGRAM_CHAT_ID", "")

# ── GATE 2027 Preparation Configuration ───────────────────────────────────────
QUESTIONS_PER_SESSION: int = int(os.environ.get("QUESTIONS_PER_SESSION", "10"))
QUIZ_INTERVAL_HOURS: int = int(os.environ.get("QUIZ_INTERVAL_HOURS", "3"))
STUDY_PLAN_DAYS: int = int(os.environ.get("STUDY_PLAN_DAYS", "90"))
GATE_BRANCH: str = os.environ.get("GATE_BRANCH", "CSE")
TIMEZONE: str = os.environ.get("TIMEZONE", "Asia/Kolkata")

GA_ENABLED: bool = _env_bool("GA_ENABLED", True)
PYQ_ENABLED: bool = _env_bool("PYQ_ENABLED", True)
SPACED_REPETITION: bool = _env_bool("SPACED_REPETITION", True)
WEEKLY_REVISION: bool = _env_bool("WEEKLY_REVISION", True)
ADAPTIVE_DIFFICULTY: bool = _env_bool("ADAPTIVE_DIFFICULTY", True)
DUPLICATE_DETECTION: bool = _env_bool("DUPLICATE_DETECTION", True)
LEARNING_RESOURCE_LINKS: bool = _env_bool("LEARNING_RESOURCE_LINKS", True)
MOCK_TEST_ENABLED: bool = _env_bool("MOCK_TEST_ENABLED", True)

# ── Bot Mode (defaults to "gate"; supports "aptitude" if explicitly requested)
BOT_MODE: str = os.environ.get("BOT_MODE", "gate").strip().lower()

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO").upper()


def validate_config() -> bool:
    """Return True only if all mandatory Telegram credentials are present."""
    missing = []
    if not TELEGRAM_BOT_TOKEN:
        missing.append("TELEGRAM_BOT_TOKEN")
    if not TELEGRAM_CHAT_ID:
        missing.append("TELEGRAM_CHAT_ID")
    if missing:
        logging.critical("Missing required env vars: %s", ", ".join(missing))
        return False
    return True
