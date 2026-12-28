"""gate_formatter.py — Telegram HTML Formatter for GATE 2027 CSE Personal Teacher.

Strictly enforces:
1. Inline Q&A order: QUESTION -> OPTIONS -> ANSWER -> EXPLANATION -> GATE TRAP -> KEY TAKEAWAY -> NEXT QUESTION.
2. NEVER groups answers at the bottom.
3. Long/big concepts receive a concise short explanation + verified learning resource link + focus guidance.
4. Adaptive chunking keeps every Telegram message <= 3500 chars without truncating any question.
"""

import re
from typing import Any

import config
from gate_resources import get_learning_resource, is_long_explanation, make_short_explanation
from gate_syllabus import CS_SECTIONS, GATE_SYLLABUS, get_all_subtopics

SAFE_MSG_LIMIT = 3500


def _esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _format_code(text: str) -> str:
    parts = re.split(r"(```[\s\S]*?```)", text)
    out = []
    for part in parts:
        if part.startswith("```") and part.endswith("```"):
            inner = part[3:-3]
            first_nl = inner.find("\n")
            if first_nl != -1 and inner[:first_nl].strip().lower() in ("c", "cpp", "python", "sql", "java"):
                inner = inner[first_nl + 1:]
            out.append(f"<pre><code>{_esc(inner.strip())}</code></pre>")
        else:
            out.append(_esc(part))
    return "".join(out)


def _difficulty_badge(difficulty: str) -> str:
    mapping = {
        "foundation": "🟢 Foundation",
        "intermediate": "🟡 Intermediate",
        "gate": "🟠 GATE Level",
        "advanced": "🔴 Advanced",
    }
    return mapping.get(difficulty.lower(), "🟠 GATE Level")


def _marking_note(q_type: str, marks: int, is_mock: bool) -> str:
    if not is_mock:
        return f"{marks}M"
    if q_type == "MCQ":
        neg = "-0.33" if marks == 1 else "-0.67"
        return f"+{marks} / {neg}"
    return f"+{marks} / 0 neg"


def format_single_qa(i: int, q: dict[str, Any], is_mock: bool = False) -> str:
    """Format one self-contained GATE question immediately followed by its answer & explanation."""
    lines: list[str] = []
    q_type = q.get("type", "MCQ")
    marks = q.get("marks", 2)
    diff = _difficulty_badge(q.get("difficulty", "gate"))
    subject = q.get("subject", "")
    topic = q.get("topic", "")
    subtopic = q.get("subtopic", "")
    source = q.get("source", "GATE-STYLE PRACTICE QUESTION")
    pyq_year = q.get("pyq_year")
    ans = q.get("answer", "")
    concept = q.get("concept", "")
    gate_trap = q.get("gate_trap", "")
    key_concept = q.get("key_concept", "")

    # 1. Question Header & Syllabus Breadcrumb
    mark_label = _marking_note(q_type, marks, is_mock)
    lines.append(f"<b>Q{i}. [{q_type} · {mark_label} · {diff}]</b>")
    breadcrumb = f"<i>📌 {_esc(subject)} › {_esc(topic)} › {_esc(subtopic)}</i>" if subtopic else f"<i>📌 {_esc(subject)} › {_esc(topic)}</i>"
    lines.append(breadcrumb)

    if source == "GATE PYQ — VERIFIED" and pyq_year:
        lines.append(f"<i>🏷️ GATE CSE {pyq_year} PYQ — VERIFIED</i>")
    else:
        lines.append("<i>🏷️ GATE-STYLE PRACTICE QUESTION</i>")

    lines.append("")
    lines.append(_format_code(q["q"]))
    lines.append("")

    # 2. Options (MCQ / MSQ) or NAT prompt
    if q_type in ("MCQ", "MSQ") and q.get("options"):
        for opt_key in sorted(q["options"].keys()):
            lines.append(f"<b>{opt_key})</b> {_esc(q['options'][opt_key])}")
        if q_type == "MSQ":
            lines.append("<i>(MSQ: Select all correct options — no negative marking)</i>")
        lines.append("")
    elif q_type == "NAT":
        lines.append("<i>[NAT: Enter Numerical Answer — no negative marking]</i>\n")

    # 3. Immediate Answer
    if q_type == "MSQ" and q.get("msq_answers"):
        ans_display = ", ".join(q["msq_answers"])
    else:
        ans_display = str(ans)
    lines.append(f"<b>✅ Correct Answer: {_esc(ans_display)}</b> <i>({q_type})</i>")

    if concept:
        lines.append(f"<b>📌 Concept:</b> {_esc(concept)}")

    # 4. Explanation (Short inline OR concise summary + verified learning resource for big concepts)
    resource = get_learning_resource(q) if config.LEARNING_RESOURCE_LINKS else None
    use_resource_mode = bool(resource and is_long_explanation(q))

    if use_resource_mode and resource:
        short_exp = make_short_explanation(q)
        lines.append(f"\n<b>📖 Short Explanation:</b>\n{_format_code(short_exp)}")
        lines.append(f"\n<b>📚 Learn This Concept:</b>\n{_esc(resource['learn_prompt'])}")
        lines.append(f'🔗 <b>Learning Resource:</b> <a href="{resource["url"]}">{_esc(resource["title"])}</a>')
        lines.append(f"<b>🎯 Focus on:</b> {_esc(resource['focus_on'])}")
    else:
        lines.append(f"\n<b>📖 Explanation:</b>\n{_format_code(q['explanation'])}")
        if resource:
            lines.append(f'🔗 <b>Further Reading:</b> <a href="{resource["url"]}">{_esc(resource["title"])}</a>')

    # 5. GATE Trap
    if gate_trap:
        lines.append(f"\n<b>⚠️ GATE Trap:</b>\n{_esc(gate_trap)}")

    # 6. Key Takeaway
    if key_concept:
        lines.append(f"\n<b>💡 Key Takeaway:</b>\n{_esc(key_concept)}")

    return "\n".join(lines)


def build_progress_summary(state: dict[str, Any], questions: list[dict[str, Any]]) -> str:
    """Build the GATE 2027 progress & session coverage summary block."""
    current_day = state.get("current_day", 1)
    total_days = config.STUDY_PLAN_DAYS
    syllabus_db = state.get("syllabus_db", {})

    # Count CS subjects & subtopics with at least 1 practiced question (including current session)
    covered_cs_subjects = {
        rec["subject"]
        for rec in syllabus_db.values()
        if rec.get("subject") in CS_SECTIONS and rec.get("questions_attempted", 0) > 0
    }
    practiced_subtopic_keys = {
        key
        for key, rec in syllabus_db.items()
        if rec.get("subject") in CS_SECTIONS and rec.get("questions_attempted", 0) > 0
    }
    for q in questions:
        subj = q.get("subject", "")
        if subj in CS_SECTIONS:
            covered_cs_subjects.add(subj)
            practiced_subtopic_keys.add(f"{subj}::{q.get('topic', '')}::{q.get('subtopic', '')}")

    subtopics_practiced = len(practiced_subtopic_keys)
    total_cs_subtopics = len(get_all_subtopics(include_ga=False))

    total_attempted = state.get("total_questions_sent", 0) + len(questions)
    pyqs_solved = state.get("pyqs_sent", 0) + sum(
        1 for q in questions if q.get("source") == "GATE PYQ — VERIFIED"
    )
    weak_topics = state.get("weak_topics", [])

    subjects_in_session = sorted(set(q.get("subject", "") for q in questions))
    topics_in_session = sorted(set(q.get("topic", "") for q in questions))

    lines = [
        "━━━━━━━━━━━━━━━━━━━━━━━━━",
        f"📊 <b>GATE 2027 {config.GATE_BRANCH} PROGRESS</b>",
        f"• <b>Preparation Day:</b> {current_day} / {total_days}",
        f"• <b>CS Subjects Covered:</b> {len(covered_cs_subjects)} / {len(CS_SECTIONS)}",
        f"• <b>CS Subtopics Practiced:</b> {subtopics_practiced} / {total_cs_subtopics}",
        f"• <b>Questions Practiced:</b> {total_attempted} (PYQs: {pyqs_solved})",
    ]

    # Overall accuracy if user performance records exist
    perf = state.get("performance", {})
    tracked_att = perf.get("attempted", 0)
    if tracked_att > 0:
        acc = round((perf.get("correct", 0) / tracked_att) * 100)
        lines.append(f"• <b>Overall Accuracy:</b> {acc}%")

    if weak_topics:
        lines.append(f"• <b>Weak Areas:</b> {', '.join(_esc(w) for w in weak_topics[:4])}")

    lines.append("")
    lines.append(f"📚 <b>Session Subjects:</b> {', '.join(_esc(s) for s in subjects_in_session)}")
    lines.append(f"📌 <b>Session Topics:</b> {', '.join(_esc(t) for t in topics_in_session)}")
    lines.append(f"⏰ <b>Next Session:</b> in {config.QUIZ_INTERVAL_HOURS} hours")
    lines.append("━━━━━━━━━━━━━━━━━━━━━━━━━")
    return "\n".join(lines)


def build_gate_quiz_messages(
    questions: list[dict[str, Any]],
    session_theme: str,
    state: dict[str, Any],
    session_mode: str = "regular",
) -> tuple[list[str], str]:
    """Adaptively pack 10 self-contained inline Q&A blocks into Telegram HTML messages <= 3500 chars."""
    session_num = state.get("session_count", 0) + 1
    current_day = state.get("current_day", 1)
    phase_name = state.get("phase_name", "Phase 1: Foundation")
    is_mock = session_mode == "mock"

    parts = session_theme.split(" — ", 1)
    sub_title = parts[0] if parts else "Computer Science"
    top_title = parts[1] if len(parts) > 1 else "Mixed"

    mode_banner = {
        "regular": "📖 Regular Concept Session",
        "weekly_revision": "🔁 Weekly Revision Session (Day 7 Cycle)",
        "mock": "📝 GATE 2027 Mock Test Mode (MCQ: -1/3, MSQ/NAT: 0 neg)",
    }.get(session_mode, "📖 Regular Concept Session")

    session_header = (
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎯 <b>GATE 2027 {config.GATE_BRANCH} — DAY {current_day} / {config.STUDY_PLAN_DAYS} | SESSION #{session_num}</b>\n"
        f"📚 <b>Subject:</b> {_esc(sub_title)}\n"
        f"📌 <b>Topic:</b> {_esc(top_title)}\n"
        f"🔥 <b>Mode:</b> {mode_banner}\n"
        f"📅 <i>{_esc(phase_name)}</i>\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    )

    qa_blocks = [format_single_qa(i + 1, q, is_mock=is_mock) for i, q in enumerate(questions)]
    summary_footer = build_progress_summary(state, questions)

    messages: list[str] = []
    current_msg = session_header

    for qa_text in qa_blocks:
        entry = qa_text + "\n\n━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        if len(current_msg) + len(entry) > SAFE_MSG_LIMIT and current_msg.strip():
            messages.append(current_msg.rstrip())
            current_msg = f"<b>🎯 GATE 2027 {config.GATE_BRANCH} — DAY {current_day} (Continued)</b>\n\n" + entry
        else:
            current_msg += entry

    if len(current_msg) + len(summary_footer) > SAFE_MSG_LIMIT:
        messages.append(current_msg.rstrip())
        messages.append(summary_footer)
    else:
        # Avoid double horizontal divider when appending directly after the last Q&A block
        trimmed_footer = summary_footer.removeprefix("━━━━━━━━━━━━━━━━━━━━━━━━━\n")
        current_msg += trimmed_footer
        messages.append(current_msg.rstrip())

    return messages, session_theme
