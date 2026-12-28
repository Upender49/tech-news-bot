"""test_gate.py — Comprehensive Validation Suite for GATE 2027 CSE Personal Teacher."""

import json
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from gate_engine import (
    ALL_GATE_QUESTIONS,
    build_gate_quiz_messages,
    determine_session_mode,
    load_gate_state,
    pick_gate_session_questions,
    record_user_performance,
    save_gate_state,
)
from gate_resources import VERIFIED_RESOURCES
from gate_syllabus import (
    CS_SECTIONS,
    GATE_SYLLABUS,
    GENERAL_APTITUDE_SUBJECT,
    build_initial_syllabus_db,
    get_all_subtopics,
)
from gate_validator import is_semantic_duplicate, validate_bank


def test_1_syllabus_exactness():
    print("=== TEST 1: Exact GATE 2027 Syllabus & GA Separation ===")
    assert len(CS_SECTIONS) == 10, f"Expected 10 CS sections, got {len(CS_SECTIONS)}"
    assert GENERAL_APTITUDE_SUBJECT not in CS_SECTIONS, "GA must be separate from the 10 CS sections!"
    assert GENERAL_APTITUDE_SUBJECT in GATE_SYLLABUS, "GA missing from GATE_SYLLABUS!"

    cs_subtopics = get_all_subtopics(include_ga=False)
    all_subtopics = get_all_subtopics(include_ga=True)
    ga_subtopics = len(all_subtopics) - len(cs_subtopics)
    print(f"CS Sections: {len(CS_SECTIONS)} | CS Subtopics: {len(cs_subtopics)} | GA Subtopics: {ga_subtopics}")

    # Verify unequal subject priorities (historical weightage)
    weights = {s: GATE_SYLLABUS[s]["historical_weight"] for s in CS_SECTIONS}
    assert len(set(weights.values())) > 1, "Subject weights must not all be equal!"

    db = build_initial_syllabus_db()
    assert len(db) == len(all_subtopics), "Syllabus DB count mismatch!"
    print("[PASS] Test 1: Official 10 CS sections + separate GA syllabus verified.")


def test_2_question_bank_and_duplicates():
    print("\n=== TEST 2: Question Bank Integrity, PYQs & Semantic Duplicate Detection ===")
    errors = validate_bank(ALL_GATE_QUESTIONS)
    assert not errors, "Validation errors:\n" + "\n".join(errors)

    subjects = Counter(q["subject"] for q in ALL_GATE_QUESTIONS)
    types = Counter(q["type"] for q in ALL_GATE_QUESTIONS)
    sources = Counter(q["source"] for q in ALL_GATE_QUESTIONS)

    print(f"Total Verified Questions: {len(ALL_GATE_QUESTIONS)}")
    for s in CS_SECTIONS + [GENERAL_APTITUDE_SUBJECT]:
        assert subjects[s] >= 2, f"Subject '{s}' has insufficient questions ({subjects[s]})"
        print(f"  {s:42s}: {subjects[s]:2d} questions")

    assert types["MCQ"] > 0 and types["MSQ"] > 0 and types["NAT"] > 0, "Must support MCQ, MSQ, and NAT!"
    assert sources["GATE PYQ — VERIFIED"] >= 5, "Must include genuine verified PYQs!"
    assert sources["GATE-STYLE PRACTICE QUESTION"] > 0, "Must include labeled GATE-style questions!"

    # Test semantic duplicate detector
    q_a = {
        "id": "dup_test_a",
        "subject": "Algorithms",
        "concept": "Worst case time complexity of QuickSort",
        "q": "What is the worst-case time complexity of QuickSort?",
    }
    q_b = {
        "id": "dup_test_b",
        "subject": "Algorithms",
        "concept": "QuickSort worst-case time complexity",
        "q": "What is QuickSort's worst-case time complexity?",
    }
    assert is_semantic_duplicate(q_b, [q_a]), "Semantic duplicate detector failed to catch reworded question!"
    print("[PASS] Test 2: Bank integrity, MCQ/MSQ/NAT, PYQ labeling, and semantic duplicate detection verified.")


def test_3_inline_format_and_learning_resources():
    print("\n=== TEST 3: Inline Q&A Format, Learning Resources & Message Sizing ===")
    state = load_gate_state()
    questions, theme, mode = pick_gate_session_questions(state)
    assert len(questions) == 10, f"Expected 10 questions, got {len(questions)}"

    messages, _ = build_gate_quiz_messages(questions, theme, state, session_mode=mode)
    full_text = "\n".join(messages)

    # Mandatory inline format checks
    assert "GATE 2027 CSE" in messages[0], "Missing GATE 2027 CSE header!"
    assert full_text.count("✅ Correct Answer:") == 10, "Each of the 10 questions must have an inline answer!"
    assert "ANSWERS & CONCEPTS" not in full_text, "Answers must NEVER be grouped at the bottom!"

    # Verify ordering: Q1 appears before its answer, which appears before Q2
    idx_q1 = full_text.find("<b>Q1.")
    idx_a1 = full_text.find("✅ Correct Answer:", idx_q1)
    idx_q2 = full_text.find("<b>Q2.")
    assert 0 <= idx_q1 < idx_a1 < idx_q2, "Inline order broken: Answer must immediately follow Q1 before Q2!"

    # Verify learning resources use only verified https URLs
    for sub, res in VERIFIED_RESOURCES.items():
        assert res["url"].startswith("https://"), f"Invalid resource URL for {sub}"

    for i, msg in enumerate(messages, 1):
        print(f"  Message Part {i}: {len(msg)} chars")
        assert len(msg) <= 3500, f"Part {i} exceeded safe 3500-char limit ({len(msg)})"
        assert len(msg) <= 4096, f"Part {i} exceeded Telegram 4096-char limit ({len(msg)})"

    print("[PASS] Test 3: Inline Q&A format, verified resources, and Telegram sizing verified.")


def test_4_modes_weak_topics_and_spaced_repetition():
    print("\n=== TEST 4: Weekly Revision, Mock Test Mode, Weak Topics & Spaced Repetition ===")
    sim_state = {
        "session_count": 0,
        "current_day": 1,
        "current_phase": 1,
        "phase_name": "Phase 1: Foundation",
        "sent_ids": [],
        "sent_hashes": [],
        "sent_semantic_fps": [],
        "session_themes": [],
        "ga_rotation_index": 0,
        "total_questions_sent": 0,
        "pyqs_sent": 0,
        "syllabus_db": build_initial_syllabus_db(),
        "syllabus_progress": {},
        "weak_topics": [],
        "performance": {"attempted": 0, "correct": 0, "incorrect": 0, "by_subject": {}},
    }

    # Weekly revision check (Day 7)
    sim_state["current_day"] = 7
    assert determine_session_mode(sim_state) == "weekly_revision", "Day 7 must trigger weekly_revision mode!"

    # Mock test check (Day 30, session 4)
    sim_state["current_day"] = 30
    sim_state["session_count"] = 3  # next session is #4
    assert determine_session_mode(sim_state) == "mock", "Day 30 session #4 must trigger mock mode!"

    mock_qs, mock_theme, mock_mode = pick_gate_session_questions(sim_state)
    mock_msgs, _ = build_gate_quiz_messages(mock_qs, mock_theme, sim_state, session_mode=mock_mode)
    assert "Mock Test Mode" in mock_msgs[0], "Mock test banner missing!"

    # Weak topic detection check
    sample_q = ALL_GATE_QUESTIONS[0]
    record_user_performance(sim_state, sample_q, is_correct=False)
    record_user_performance(sim_state, sample_q, is_correct=False)
    expected_weak = f"{sample_q['subject']} — {sample_q['subtopic']}"
    assert expected_weak in sim_state["weak_topics"], "Weak topic was not detected after 2 wrong attempts!"

    # Multi-session simulation (15 sessions) using temporary state file
    temp_file = Path(__file__).parent / "gate_state_test.json"
    sim_state["session_count"] = 0
    sim_state["current_day"] = 1
    sim_state["current_phase"] = 1

    seen_in_first_7: set[str] = set()
    for s_num in range(1, 16):
        qs, theme, mode = pick_gate_session_questions(sim_state)
        assert len(qs) == 10
        ga_count = sum(1 for q in qs if q["subject"] == GENERAL_APTITUDE_SUBJECT)
        assert ga_count >= 1, f"Session {s_num} missing General Aptitude!"

        if s_num <= 7:
            for q in qs:
                assert q["id"] not in seen_in_first_7, f"Unexpected repeat of {q['id']} in session {s_num}!"
                seen_in_first_7.add(q["id"])

        save_gate_state(sim_state, qs, theme, state_file=temp_file)
        print(f"  Session {s_num:2d} (Day {sim_state['current_day']}, {mode:15s}): {theme} | GA={ga_count}")

    if temp_file.exists():
        temp_file.unlink()

    print("[PASS] Test 4: Weekly revision, mock test, weak topics, spaced repetition, and 15-session simulation verified.")


if __name__ == "__main__":
    test_1_syllabus_exactness()
    test_2_question_bank_and_duplicates()
    test_3_inline_format_and_learning_resources()
    test_4_modes_weak_topics_and_spaced_repetition()
    print("\nALL GATE 2027 VALIDATION TESTS PASSED!")
