"""gate_engine.py — GATE 2027 CSE Personal Teacher Core Learning Engine.

Responsibilities:
- Persistent state & structured syllabus database management (preserving question history)
- Priority-based subject/topic allocation using historical weightage, dependencies, weak areas, and remaining syllabus
- 90-day 7-phase roadmap with adaptive difficulty progression
- Spaced repetition scheduling (Day 1 -> 3 -> 7 -> 14 -> 30 -> 60)
- Weekly revision (every 7th day) & periodic GATE Mock Test sessions
- Continuous General Aptitude rotation (Verbal / Quantitative / Analytical / Spatial)
- Exact & semantic duplicate prevention
"""

import json
import logging
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import config
from gate_formatter import build_gate_quiz_messages
from gate_generator import generate_fresh_question
from gate_questions import ALL_GATE_QUESTIONS
from gate_syllabus import (
    CS_SECTIONS,
    GATE_SYLLABUS,
    GENERAL_APTITUDE_SUBJECT,
    build_initial_syllabus_db,
)
from gate_validator import compute_question_hash, compute_semantic_fingerprint

logger = logging.getLogger(__name__)

STATE_FILE = Path(__file__).parent / "gate_state.json"
RECENT_ARCHETYPE_WINDOW = 24

GA_ROTATION = [
    "Quantitative Aptitude",
    "Verbal Aptitude",
    "Analytical Aptitude",
    "Spatial Aptitude",
]

# Spaced repetition review intervals (in days)
SPACED_REPETITION_INTERVALS = [1, 3, 7, 14, 30, 60]

PHASE_MAP = [
    (1, 10, 1, "Phase 1: Foundation"),
    (11, 35, 2, "Phase 2: Core High-Weightage Subjects"),
    (36, 50, 3, "Phase 3: Remaining Syllabus Completion"),
    (51, 60, 4, "Phase 4: Verified PYQ Practice"),
    (61, 70, 5, "Phase 5: Systematic Revision"),
    (71, 80, 6, "Phase 6: Advanced & Mixed Practice"),
    (81, 90, 7, "Phase 7: Full GATE Mock Tests"),
]


def _today_str() -> str:
    try:
        tz = ZoneInfo(config.TIMEZONE)
        return datetime.now(tz).strftime("%Y-%m-%d")
    except Exception:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def get_current_phase(day: int) -> tuple[int, str]:
    for start, end, phase_num, phase_title in PHASE_MAP:
        if start <= day <= end:
            return phase_num, phase_title
    return 7, "Phase 7: Full GATE Mock Tests"


def _init_empty_state(preserved_sent_ids: list[str] | None = None, preserved_hashes: list[str] | None = None) -> dict[str, Any]:
    return {
        "session_count": 0,
        "start_date": _today_str(),
        "current_day": 1,
        "current_phase": 1,
        "phase_name": "Phase 1: Foundation",
        "sent_ids": list(preserved_sent_ids or []),
        "sent_hashes": list(preserved_hashes or []),
        "sent_semantic_fps": [],
        "recent_archetypes": [],
        "session_themes": [],
        "ga_rotation_index": 0,
        "total_questions_sent": 0,
        "pyqs_sent": 0,
        "syllabus_db": build_initial_syllabus_db(),
        "syllabus_progress": {},
        "weak_topics": [],
        "performance": {"attempted": 0, "correct": 0, "incorrect": 0, "by_subject": {}},
    }


def _ensure_state_schema(data: dict[str, Any]) -> dict[str, Any]:
    """Upgrade older gate_state.json files cleanly without losing sent_ids history."""
    base = _init_empty_state()
    for k, v in base.items():
        if k not in data:
            data[k] = v

    # Ensure every official GATE 2027 subtopic exists in syllabus_db
    full_db = build_initial_syllabus_db()
    existing_db = data.get("syllabus_db") or {}
    for key, rec in full_db.items():
        if key not in existing_db:
            existing_db[key] = rec
    data["syllabus_db"] = existing_db

    # Refresh phase metadata from current_day so upgraded states stay consistent
    phase_num, phase_title = get_current_phase(int(data.get("current_day", 1)))
    data["current_phase"] = phase_num
    data["phase_name"] = phase_title

    # Deduplicate preserved sent_ids / sent_hashes in-place (keeping EVERY historical entry permanently)
    if data.get("sent_ids"):
        data["sent_ids"] = list(dict.fromkeys(data["sent_ids"]))
    if data.get("sent_hashes"):
        data["sent_hashes"] = list(dict.fromkeys(data["sent_hashes"]))

    # Backfill hashes & syllabus_db progress from preserved sent_ids on legacy state upgrade
    if data.get("sent_ids"):
        id_to_q = {q["id"]: q for q in ALL_GATE_QUESTIONS}
        existing_hashes = set(data.get("sent_hashes", []))
        for qid in data["sent_ids"]:
            if qid in id_to_q:
                h = compute_question_hash(id_to_q[qid]["q"])
                if h not in existing_hashes:
                    data.setdefault("sent_hashes", []).append(h)
                    existing_hashes.add(h)
        has_db_progress = any(
            rec.get("questions_attempted", 0) > 0 for rec in existing_db.values()
        )
        if not has_db_progress:
            backfilled_total = 0
            backfilled_pyqs = 0
            for qid in data["sent_ids"]:
                q = id_to_q.get(qid)
                if not q:
                    continue
                backfilled_total += 1
                if q.get("source") == "GATE PYQ — VERIFIED":
                    backfilled_pyqs += 1
                key = f"{q['subject']}::{q['topic']}::{q['subtopic']}"
                rec = existing_db.get(key)
                if rec:
                    rec["questions_attempted"] = rec.get("questions_attempted", 0) + 1
                    rec["completion_status"] = "In Progress"
                    rec["revision_status"] = "Scheduled"
            if data.get("total_questions_sent", 0) == 0:
                data["total_questions_sent"] = backfilled_total
            if data.get("pyqs_sent", 0) == 0:
                data["pyqs_sent"] = backfilled_pyqs
    return data


def load_gate_state(state_file: Path | None = None) -> dict[str, Any]:
    target = state_file or STATE_FILE
    if not target.exists():
        return _init_empty_state()
    try:
        with open(target, "r", encoding="utf-8") as f:
            data = json.load(f)
        data = _ensure_state_schema(data)
        logger.info(
            "Loaded GATE state: session #%d, Day %d, Phase %d",
            data.get("session_count", 0),
            data.get("current_day", 1),
            data.get("current_phase", 1),
        )
        return data
    except Exception as exc:
        logger.warning("Failed to read %s (%s). Initializing fresh state.", target, exc)
        return _init_empty_state()


def _next_review_interval(times_practiced: int, is_weak: bool = False) -> int:
    if is_weak:
        return 2
    idx = min(max(times_practiced - 1, 0), len(SPACED_REPETITION_INTERVALS) - 1)
    return SPACED_REPETITION_INTERVALS[idx]


def record_user_performance(
    state: dict[str, Any],
    question: dict[str, Any],
    is_correct: bool,
) -> None:
    """Update accuracy, weak-topic detection, and spaced-repetition interval after an attempt."""
    perf = state.setdefault("performance", {"attempted": 0, "correct": 0, "incorrect": 0, "by_subject": {}})
    perf["attempted"] += 1
    if is_correct:
        perf["correct"] += 1
    else:
        perf["incorrect"] += 1

    subj = question["subject"]
    sub_perf = perf["by_subject"].setdefault(subj, {"attempted": 0, "correct": 0})
    sub_perf["attempted"] += 1
    if is_correct:
        sub_perf["correct"] += 1

    key = f"{question['subject']}::{question['topic']}::{question['subtopic']}"
    rec = state.get("syllabus_db", {}).get(key)
    if rec:
        rec["questions_attempted"] = rec.get("questions_attempted", 0) + 1
        if is_correct:
            rec["correct"] = rec.get("correct", 0) + 1
        rec["accuracy"] = round(rec["correct"] / rec["questions_attempted"], 3)

        weak_list = state.setdefault("weak_topics", [])
        label = f"{question['subject']} — {question['subtopic']}"
        if rec["accuracy"] < 0.65 and rec["questions_attempted"] >= 2:
            if label not in weak_list:
                weak_list.append(label)
            rec["next_review_day"] = state.get("current_day", 1) + 2
            rec["revision_status"] = "due"
        elif label in weak_list and rec["accuracy"] >= 0.75:
            weak_list.remove(label)


def save_gate_state(
    state: dict[str, Any],
    questions: list[dict[str, Any]],
    session_theme: str,
    state_file: Path | None = None,
) -> None:
    """Persist updated session count, day/phase progression, question history, and syllabus DB."""
    target_file = state_file or STATE_FILE
    sessions_per_day = max(24 // max(config.QUIZ_INTERVAL_HOURS, 1), 1)

    state["session_count"] = state.get("session_count", 0) + 1
    state["current_day"] = min((state["session_count"] // sessions_per_day) + 1, config.STUDY_PLAN_DAYS)
    phase_num, phase_name = get_current_phase(state["current_day"])
    state["current_phase"] = phase_num
    state["phase_name"] = phase_name

    # Update permanent question history (NEVER truncated or cycled — guarantees zero repeats forever)
    new_ids = [q["id"] for q in questions]
    new_hashes = [compute_question_hash(q["q"]) for q in questions]
    new_fps = [compute_semantic_fingerprint(q) for q in questions]
    new_archetypes = [q["archetype"] for q in questions if q.get("archetype")]

    state["sent_ids"] = list(dict.fromkeys(state.get("sent_ids", []) + new_ids))
    state["sent_hashes"] = list(dict.fromkeys(state.get("sent_hashes", []) + new_hashes))
    state["sent_semantic_fps"] = list(dict.fromkeys(state.get("sent_semantic_fps", []) + new_fps))
    state["recent_archetypes"] = (state.get("recent_archetypes", []) + new_archetypes)[-RECENT_ARCHETYPE_WINDOW:]

    state["total_questions_sent"] = state.get("total_questions_sent", 0) + len(questions)
    state["pyqs_sent"] = state.get("pyqs_sent", 0) + sum(
        1 for q in questions if q.get("source") == "GATE PYQ — VERIFIED"
    )

    # Update structured syllabus database & spaced repetition schedule
    current_day = state["current_day"]
    syllabus_db = state.setdefault("syllabus_db", build_initial_syllabus_db())
    weak_set = set(state.get("weak_topics", []))

    for q in questions:
        key = f"{q['subject']}::{q['topic']}::{q['subtopic']}"
        if key in syllabus_db:
            rec = syllabus_db[key]
            rec["questions_attempted"] = rec.get("questions_attempted", 0) + 1
            if q.get("concept") and q["concept"] not in rec["concepts_covered"]:
                rec["concepts_covered"].append(q["concept"])
            rec["highest_difficulty"] = q.get("difficulty", rec.get("highest_difficulty", "foundation"))
            rec["last_practiced_day"] = current_day
            rec["completion_status"] = "completed" if rec["questions_attempted"] >= 2 else "in_progress"
            is_weak = f"{q['subject']} — {q['subtopic']}" in weak_set
            interval = _next_review_interval(rec["questions_attempted"], is_weak=is_weak)
            rec["next_review_day"] = current_day + interval
            rec["revision_status"] = "scheduled"

    # Update session themes
    themes = state.get("session_themes", [])
    themes.append(session_theme)
    state["session_themes"] = themes[-60:]

    try:
        with open(target_file, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        logger.info(
            "Saved GATE state to %s: session #%d, Day %d, Phase %d",
            target_file.name,
            state["session_count"],
            state["current_day"],
            state["current_phase"],
        )
    except Exception as exc:
        logger.error("Failed to write %s: %s", target_file, exc)


def determine_session_mode(state: dict[str, Any]) -> str:
    """Determine whether this session is 'mock', 'weekly_revision', or 'regular'."""
    day = state.get("current_day", 1)
    phase = state.get("current_phase", 1)
    session_num = state.get("session_count", 0) + 1

    # Periodic Mock Test: Day 30/60/90 or Phase 7 every 4th session
    if config.MOCK_TEST_ENABLED:
        if (day in (30, 60, 90) and session_num % 4 == 0) or (phase == 7 and session_num % 3 == 0):
            return "mock"

    # Weekly Revision: every 7th day
    if config.WEEKLY_REVISION and day % 7 == 0:
        return "weekly_revision"

    return "regular"


def _preferred_difficulties(day: int) -> list[str]:
    """Adaptive difficulty progression across the 90-day preparation roadmap."""
    if not config.ADAPTIVE_DIFFICULTY:
        return ["foundation", "intermediate", "gate", "advanced"]
    if day <= 15:
        return ["foundation", "intermediate", "gate", "advanced"]
    if day <= 55:
        return ["gate", "intermediate", "advanced", "foundation"]
    return ["gate", "advanced", "intermediate", "foundation"]


def _score_subject_priority(subject: str, state: dict[str, Any]) -> float:
    """Priority score combining historical weight, frequency, prerequisites, weak areas, coverage & revision."""
    meta = GATE_SYLLABUS[subject]
    base_weight = meta["historical_weight"]
    freq_score = meta["historical_frequency"]

    # Recency penalty: avoid repeating same subject in back-to-back sessions
    recent_themes = state.get("session_themes", [])[-2:]
    recency_penalty = sum(22.0 for t in recent_themes if t.startswith(subject))

    # Remaining syllabus bonus
    syllabus_db = state.get("syllabus_db", {})
    sub_records = [r for r in syllabus_db.values() if r["subject"] == subject]
    uncovered = sum(1 for r in sub_records if r["completion_status"] == "not_started")
    uncovered_bonus = (uncovered / max(len(sub_records), 1)) * 14.0

    # Prerequisite readiness bonus
    prereqs = meta.get("prerequisites", [])
    prereq_bonus = 0.0
    if not prereqs:
        prereq_bonus = 3.0
    else:
        started_prereqs = sum(
            1 for p in prereqs
            if any(r["subject"] == p and r["questions_attempted"] > 0 for r in syllabus_db.values())
        )
        prereq_bonus = (started_prereqs / len(prereqs)) * 4.0

    # Weak topic bonus
    weak_bonus = 12.0 if any(subject in w for w in state.get("weak_topics", [])) else 0.0

    # Spaced repetition due bonus
    current_day = state.get("current_day", 1)
    due_count = sum(
        1 for r in sub_records
        if r.get("next_review_day") is not None and r["next_review_day"] <= current_day
    )
    revision_bonus = min(due_count * 3.0, 9.0) if config.SPACED_REPETITION else 0.0

    # Phase-based emphasis (Tier 1 in Phase 1-2, Tier 2-3 in Phase 3)
    phase = state.get("current_phase", 1)
    phase_bonus = 0.0
    if phase in (1, 2) and meta["tier"] == 1:
        phase_bonus = 6.0
    elif phase == 3 and meta["tier"] in (2, 3):
        phase_bonus = 8.0

    return base_weight + freq_score + uncovered_bonus + prereq_bonus + weak_bonus + revision_bonus + phase_bonus - recency_penalty


def select_session_theme(state: dict[str, Any]) -> tuple[str, str]:
    """Select the highest-priority CS subject and an uncovered/least-recent topic within it."""
    scored = [(s, _score_subject_priority(s, state)) for s in CS_SECTIONS]
    scored.sort(key=lambda x: x[1], reverse=True)

    chosen_subject = scored[0][0]
    topics = list(GATE_SYLLABUS[chosen_subject]["topics"].keys())
    recent_themes = state.get("session_themes", [])[-8:]

    # Prefer topics with unstarted subtopics AND penalize topics already themed recently
    syllabus_db = state.get("syllabus_db", {})
    topic_scores: list[tuple[str, float]] = []
    for t in topics:
        unstarted = sum(
            1 for r in syllabus_db.values()
            if r["subject"] == chosen_subject and r["topic"] == t and r["completion_status"] == "not_started"
        )
        recent_hits = sum(1 for th in recent_themes if th == f"{chosen_subject} — {t}")
        topic_scores.append((t, unstarted - recent_hits * 6.0))
    topic_scores.sort(key=lambda x: x[1], reverse=True)
    chosen_topic = topic_scores[0][0]

    return chosen_subject, chosen_topic


def _sort_by_difficulty(pool: list[dict[str, Any]], pref_order: list[str]) -> list[dict[str, Any]]:
    rank = {d: idx for idx, d in enumerate(pref_order)}
    shuffled = list(pool)
    random.shuffle(shuffled)
    shuffled.sort(key=lambda q: rank.get(q.get("difficulty", "gate"), 99))
    return shuffled


def pick_gate_session_questions(state: dict[str, Any]) -> tuple[list[dict[str, Any]], str, str]:
    """Select exactly QUESTIONS_PER_SESSION (10) STRICTLY NON-REPEATING GATE questions.

    Zero-repetition guarantee:
    - Never cycles/erases sent_ids or sent_hashes
    - Never falls back to an already-sent question
    - Uses curated static bank + verified PYQs first, then self-verifying dynamic generator
      (gate_generator.py) whenever static questions in a subject/GA area are exhausted.
    """
    target_n = config.QUESTIONS_PER_SESSION
    session_mode = determine_session_mode(state)
    current_day = state.get("current_day", 1)
    pref_diffs = _preferred_difficulties(current_day)

    sent_ids_set = set(state.get("sent_ids", [])) if config.DUPLICATE_DETECTION else set()
    sent_hashes_set = set(state.get("sent_hashes", [])) if config.DUPLICATE_DETECTION else set()
    used_archetypes: set[str] = set(state.get("recent_archetypes", []))

    def _is_unused(q: dict[str, Any]) -> bool:
        if not config.DUPLICATE_DETECTION:
            return True
        return q["id"] not in sent_ids_set and compute_question_hash(q["q"]) not in sent_hashes_set

    available = [q for q in ALL_GATE_QUESTIONS if _is_unused(q)]

    chosen_subject, chosen_topic = select_session_theme(state)
    if session_mode == "mock":
        session_theme = "Full Syllabus — GATE 2027 Mock Test"
    elif session_mode == "weekly_revision":
        session_theme = f"Weekly Revision — {chosen_subject} & Mixed Core"
    else:
        session_theme = f"{chosen_subject} — {chosen_topic}"

    selected: list[dict[str, Any]] = []
    selected_ids: set[str] = set()
    selected_hashes: set[str] = set()
    selected_fps: set[str] = set()
    session_archetypes: set[str] = set()

    def add_q(q_item: dict[str, Any]) -> bool:
        if len(selected) >= target_n:
            return False
        qid = q_item["id"]
        qhash = compute_question_hash(q_item["q"])
        fp = compute_semantic_fingerprint(q_item)
        if qid in selected_ids or qhash in selected_hashes:
            return False
        if config.DUPLICATE_DETECTION and (qid in sent_ids_set or qhash in sent_hashes_set):
            return False
        # Avoid two questions testing the exact same semantic fingerprint within the same session
        if fp in selected_fps:
            return False
        selected.append(q_item)
        selected_ids.add(qid)
        selected_hashes.add(qhash)
        selected_fps.add(fp)
        if q_item.get("archetype"):
            session_archetypes.add(q_item["archetype"])
            used_archetypes.add(q_item["archetype"])
        return True

    def add_generated(req_subject: str | None = None, req_topic: str | None = None) -> bool:
        if len(selected) >= target_n:
            return False
        gen_q = generate_fresh_question(
            sent_ids=sent_ids_set | selected_ids,
            sent_hashes=sent_hashes_set | selected_hashes,
            subject=req_subject,
            topic=req_topic,
            exclude_archetypes=used_archetypes | session_archetypes,
        )
        if gen_q is not None:
            return add_q(gen_q)
        return False

    # 1. General Aptitude (1-2 strictly unseen questions continuously rotated)
    if config.GA_ENABLED:
        ga_idx = state.get("ga_rotation_index", 0) % len(GA_ROTATION)
        ga_topic = GA_ROTATION[ga_idx]
        state["ga_rotation_index"] = ga_idx + 1

        ga_target = 2 if session_mode == "mock" else 1
        ga_pool = [q for q in available if q["subject"] == GENERAL_APTITUDE_SUBJECT and q["topic"] == ga_topic]
        if len(ga_pool) < ga_target:
            ga_pool += [q for q in available if q["subject"] == GENERAL_APTITUDE_SUBJECT and q not in ga_pool]

        ga_added = 0
        for q in _sort_by_difficulty(ga_pool, pref_diffs):
            if ga_added >= ga_target:
                break
            if add_q(q):
                ga_added += 1

        # Top up with freshly generated GA questions (NEVER repeat old GA questions!)
        while ga_added < ga_target:
            if add_generated(GENERAL_APTITUDE_SUBJECT, ga_topic):
                ga_added += 1
            elif add_generated(GENERAL_APTITUDE_SUBJECT, None):
                ga_added += 1
            else:
                break

    # 2. Verified GATE PYQ (1-2 strictly unseen verified PYQs when available)
    if config.PYQ_ENABLED:
        pyq_target = 2 if (session_mode in ("mock", "weekly_revision") or state.get("current_phase") == 4) else 1
        pyq_pool = [q for q in available if q.get("source") == "GATE PYQ — VERIFIED"]
        random.shuffle(pyq_pool)
        pyq_added = 0
        for q in pyq_pool:
            if pyq_added >= pyq_target:
                break
            if add_q(q):
                pyq_added += 1

    # 3. Spaced Repetition / Weak Areas (1-2 questions in regular, up to 4 in weekly revision)
    if config.SPACED_REPETITION:
        rev_target = 4 if session_mode == "weekly_revision" else 2
        syllabus_db = state.get("syllabus_db", {})
        weak_set = set(state.get("weak_topics", []))

        due_records = [
            r for r in syllabus_db.values()
            if (r.get("next_review_day") is not None and r["next_review_day"] <= current_day)
            or (f"{r['subject']} — {r['subtopic']}" in weak_set)
        ]
        due_subtopics = {(r["subject"], r["subtopic"]) for r in due_records}
        rev_pool = [q for q in available if (q["subject"], q["subtopic"]) in due_subtopics]
        rev_added = 0
        for q in _sort_by_difficulty(rev_pool, pref_diffs):
            if rev_added >= rev_target:
                break
            if add_q(q):
                rev_added += 1

        # If static pool for due/weak topics is exhausted, generate fresh problems on those exact subjects!
        if rev_added < rev_target and due_records:
            due_cs = [r for r in due_records if r["subject"] in CS_SECTIONS]
            random.shuffle(due_cs)
            for rec in due_cs:
                if rev_added >= rev_target:
                    break
                if add_generated(rec["subject"], rec["topic"]):
                    rev_added += 1

    # 4. Primary Theme Questions (for regular sessions) OR Multi-Subject Spread (for mock)
    if session_mode == "mock":
        cs_pool = [q for q in available if q["subject"] in CS_SECTIONS]
        for q in _sort_by_difficulty(cs_pool, pref_diffs):
            if len(selected) >= target_n:
                break
            add_q(q)
        # Fill remaining mock slots across diverse CS subjects via dynamic generator
        cs_order = sorted(CS_SECTIONS, key=lambda s: -_score_subject_priority(s, state))
        idx = 0
        while len(selected) < target_n and idx < 40:
            subj = cs_order[idx % len(cs_order)]
            add_generated(subj, None)
            idx += 1
    else:
        theme_topic_pool = [
            q for q in available
            if q["subject"] == chosen_subject and q["topic"] == chosen_topic
        ]
        for q in _sort_by_difficulty(theme_topic_pool, pref_diffs):
            if len(selected) >= min(target_n, 7):
                break
            add_q(q)

        if len(selected) < min(target_n, 7):
            theme_sub_pool = [q for q in available if q["subject"] == chosen_subject]
            for q in _sort_by_difficulty(theme_sub_pool, pref_diffs):
                if len(selected) >= min(target_n, 7):
                    break
                add_q(q)

        # Top up primary theme with freshly generated unseen questions in chosen_subject
        theme_gen_attempts = 0
        while len(selected) < min(target_n, 6) and theme_gen_attempts < 6:
            if not add_generated(chosen_subject, chosen_topic):
                if not add_generated(chosen_subject, None):
                    break
            theme_gen_attempts += 1

    # 5. Fill remaining slots from highest-priority unseen static CS questions
    if len(selected) < target_n:
        cs_remaining = [q for q in available if q["subject"] in CS_SECTIONS and q["id"] not in selected_ids]
        cs_remaining.sort(
            key=lambda q: (
                -GATE_SYLLABUS[q["subject"]]["historical_weight"],
                pref_diffs.index(q["difficulty"]) if q["difficulty"] in pref_diffs else 99,
            )
        )
        for q in cs_remaining:
            if len(selected) >= target_n:
                break
            add_q(q)

    # 6. Fill any remaining slots with freshly generated unseen CS questions (NEVER repeat!)
    cs_priority_order = sorted(CS_SECTIONS, key=lambda s: -_score_subject_priority(s, state))
    gen_tries = 0
    while len(selected) < target_n and gen_tries < 60:
        subj = cs_priority_order[gen_tries % len(cs_priority_order)]
        if not add_generated(subj, None):
            add_generated(None, None)
        gen_tries += 1

    # Hard runtime zero-repetition defense-in-depth check
    if len(selected) != target_n:
        raise RuntimeError(f"Could not assemble {target_n} unique unseen questions (got {len(selected)}).")
    if config.DUPLICATE_DETECTION:
        for q in selected:
            if q["id"] in sent_ids_set or compute_question_hash(q["q"]) in sent_hashes_set:
                raise RuntimeError(f"Duplicate question blocked by hard guard: {q['id']}")

    # Keep primary-theme questions first, followed by mixed/revision/GA for smooth learning flow
    selected.sort(key=lambda q: (0 if q["subject"] == chosen_subject else (2 if q["subject"] == GENERAL_APTITUDE_SUBJECT else 1)))

    # Update legacy syllabus_progress summary map
    progress = state.setdefault("syllabus_progress", {})
    sub_cov = progress.setdefault(chosen_subject, [])
    if chosen_topic not in sub_cov:
        sub_cov.append(chosen_topic)

    return selected[:target_n], session_theme, session_mode


__all__ = [
    "ALL_GATE_QUESTIONS",
    "build_gate_quiz_messages",
    "determine_session_mode",
    "get_current_phase",
    "load_gate_state",
    "pick_gate_session_questions",
    "record_user_performance",
    "save_gate_state",
    "select_session_theme",
]
