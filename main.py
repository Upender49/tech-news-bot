"""main.py — GATE 2027 CSE Personal Teacher Bot: Main Orchestrator.

Pipeline:
1. Validate Telegram credentials
2. Load persistent GATE 2027 learning state (preserving question history)
3. Select exactly 10 GATE-oriented questions (priority engine + GA + PYQ + spaced repetition)
4. Build inline Q&A Telegram HTML messages (<= 3500 chars each, never grouping answers at bottom)
5. Send messages sequentially with retry protection
6. Save updated syllabus progress, spaced repetition schedule, and question history
"""

import logging
import sys

import config
from sender import send_message


def setup_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL, logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def _send_all(messages: list[str], logger: logging.Logger) -> None:
    for i, msg in enumerate(messages, start=1):
        msg_len = len(msg)
        logger.info("Sending message %d/%d (%d chars)...", i, len(messages), msg_len)
        if msg_len > 4096:
            logger.critical("Message %d exceeds Telegram 4096-char limit (%d). Aborting.", i, msg_len)
            sys.exit(1)
        if not send_message(msg, parse_mode="HTML"):
            logger.critical("Failed to deliver message %d/%d.", i, len(messages))
            sys.exit(1)
        logger.info("Message %d/%d delivered.", i, len(messages))


def run_gate_session(logger: logging.Logger) -> None:
    from gate_engine import (
        build_gate_quiz_messages,
        load_gate_state,
        pick_gate_session_questions,
        save_gate_state,
    )

    logger.info("═══════════ GATE 2027 CSE Personal Teacher Starting ═══════════")
    state = load_gate_state()

    questions, session_theme, session_mode = pick_gate_session_questions(state)
    if len(questions) != config.QUESTIONS_PER_SESSION:
        logger.error(
            "Expected exactly %d questions, got %d.",
            config.QUESTIONS_PER_SESSION,
            len(questions),
        )
        sys.exit(1)

    logger.info(
        "Day %d/%d | Phase %d | Mode: %s | Theme: %s",
        state.get("current_day", 1),
        config.STUDY_PLAN_DAYS,
        state.get("current_phase", 1),
        session_mode,
        session_theme,
    )

    messages, _ = build_gate_quiz_messages(questions, session_theme, state, session_mode=session_mode)
    _send_all(messages, logger)

    save_gate_state(state, questions, session_theme)
    logger.info("Session complete. %d questions recorded. Theme: %s", len(questions), session_theme)
    logger.info("═══════════════════════════════════════════════════════════════")


def run_aptitude_session(logger: logging.Logger) -> None:
    from aptitude_engine import (
        build_aptitude_messages,
        load_aptitude_state,
        pick_aptitude_session_questions,
        save_aptitude_state,
    )

    logger.info("═══════════ Aptitude Master Bot Starting ═══════════")
    state = load_aptitude_state()
    questions, session_theme, current_phase = pick_aptitude_session_questions(state)
    if len(questions) != config.QUESTIONS_PER_SESSION:
        logger.error("Expected %d questions, got %d.", config.QUESTIONS_PER_SESSION, len(questions))
        sys.exit(1)

    messages = build_aptitude_messages(questions, session_theme, current_phase, state)
    _send_all(messages, logger)
    save_aptitude_state(state, [q["id"] for q in questions], session_theme)
    logger.info("Aptitude session complete.")


def run() -> None:
    logger = logging.getLogger("main")
    if not config.validate_config():
        logger.critical("Aborting — Configure TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID.")
        sys.exit(1)

    if config.BOT_MODE == "aptitude":
        run_aptitude_session(logger)
    else:
        run_gate_session(logger)


if __name__ == "__main__":
    setup_logging()
    run()
