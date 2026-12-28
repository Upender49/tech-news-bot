"""gate_validator.py — Question/Answer Verification & Exact/Semantic Duplicate Detection.

Separates validation and duplicate detection from question selection and formatting.
"""

import hashlib
import re
from typing import Any

from gate_syllabus import is_valid_syllabus_mapping

VALID_TYPES = {"MCQ", "MSQ", "NAT"}
VALID_DIFFICULTIES = {"foundation", "intermediate", "gate", "advanced"}
VALID_SOURCES = {"GATE PYQ — VERIFIED", "GATE-STYLE PRACTICE QUESTION"}

_STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "of", "in", "on", "to", "for",
    "with", "and", "or", "by", "from", "that", "this", "which", "following",
    "what", "consider", "given", "be", "as", "at", "it", "if", "then", "does",
    "do", "has", "have", "can", "will", "not", "all", "apply", "select",
}


def compute_question_hash(question_text: str) -> str:
    """Deterministic SHA-256 hash of normalized question stem for exact duplicate checks."""
    norm = re.sub(r"\s+", " ", question_text.strip().lower())
    norm = re.sub(r"[^\w\s]", "", norm)
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]


def compute_semantic_tokens(question: dict[str, Any]) -> set[str]:
    """Extract normalized semantic token set from question stem + concept."""
    combined = f"{question.get('q', '')} {question.get('concept', '')}".lower()
    tokens = re.findall(r"[a-z0-9_]+", combined)
    return {t for t in tokens if len(t) > 2 and t not in _STOPWORDS}


def compute_semantic_fingerprint(question: dict[str, Any]) -> str:
    """Stable semantic hash combining subject, subtopic, and sorted key concept tokens."""
    concept_tokens = sorted(
        t for t in re.findall(r"[a-z0-9]+", question.get("concept", "").lower())
        if len(t) > 2 and t not in _STOPWORDS
    )
    raw = f"{question.get('subject', '').lower()}|{question.get('subtopic', '').lower()}|{' '.join(concept_tokens)}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def is_semantic_duplicate(
    candidate: dict[str, Any],
    existing_questions: list[dict[str, Any]],
    jaccard_threshold: float = 0.72,
) -> bool:
    """Detect whether candidate is an exact or semantic duplicate of any existing question."""
    cand_hash = compute_question_hash(candidate.get("q", ""))
    cand_tokens = compute_semantic_tokens(candidate)

    for prev in existing_questions:
        if prev.get("id") == candidate.get("id"):
            return True
        if compute_question_hash(prev.get("q", "")) == cand_hash:
            return True
        # Only compare semantic overlap within the same subject
        if prev.get("subject") != candidate.get("subject"):
            continue
        prev_tokens = compute_semantic_tokens(prev)
        if not cand_tokens or not prev_tokens:
            continue
        union = cand_tokens | prev_tokens
        inter = cand_tokens & prev_tokens
        if union and (len(inter) / len(union)) >= jaccard_threshold:
            return True
    return False


def validate_question(q: dict[str, Any]) -> list[str]:
    """Validate a single GATE question dict. Returns a list of error strings (empty = valid)."""
    errors: list[str] = []
    qid = q.get("id", "<missing-id>")

    for req in ("id", "subject", "topic", "subtopic", "concept", "type", "marks", "difficulty", "source", "q", "answer", "explanation"):
        if req not in q or q[req] is None or (isinstance(q[req], str) and not q[req].strip()):
            errors.append(f"[{qid}] Missing or empty required field '{req}'")

    if errors:
        return errors

    # Official syllabus mapping check
    if not is_valid_syllabus_mapping(q["subject"], q["topic"], q["subtopic"]):
        errors.append(
            f"[{qid}] Invalid GATE 2027 syllabus mapping: "
            f"{q['subject']} > {q['topic']} > {q['subtopic']}"
        )

    q_type = q["type"]
    if q_type not in VALID_TYPES:
        errors.append(f"[{qid}] Invalid question type '{q_type}' (must be MCQ, MSQ, or NAT)")

    if q["marks"] not in (1, 2):
        errors.append(f"[{qid}] Invalid marks '{q['marks']}' (must be 1 or 2)")

    if q["difficulty"] not in VALID_DIFFICULTIES:
        errors.append(f"[{qid}] Invalid difficulty '{q['difficulty']}' (must be one of {VALID_DIFFICULTIES})")

    source = q["source"]
    if source not in VALID_SOURCES:
        errors.append(f"[{qid}] Invalid source '{source}' (must be one of {VALID_SOURCES})")

    if source == "GATE PYQ — VERIFIED":
        year = q.get("pyq_year")
        if not isinstance(year, int) or year < 1990 or year > 2026:
            errors.append(f"[{qid}] Verified PYQ must have a valid integer pyq_year (1990-2026)")
    else:
        if q.get("pyq_year") is not None:
            errors.append(f"[{qid}] Non-PYQ question must not set pyq_year")

    # Type-specific answer verification
    if q_type == "MCQ":
        opts = q.get("options")
        if not isinstance(opts, dict) or set(opts.keys()) != {"A", "B", "C", "D"}:
            errors.append(f"[{qid}] MCQ must have options A, B, C, D")
        elif q["answer"] not in opts:
            errors.append(f"[{qid}] MCQ answer '{q['answer']}' not in options")

    elif q_type == "MSQ":
        opts = q.get("options")
        msq_ans = q.get("msq_answers")
        if not isinstance(opts, dict) or set(opts.keys()) != {"A", "B", "C", "D"}:
            errors.append(f"[{qid}] MSQ must have options A, B, C, D")
        if not isinstance(msq_ans, list) or not msq_ans:
            errors.append(f"[{qid}] MSQ must specify non-empty msq_answers list")
        elif opts and not all(a in opts for a in msq_ans):
            errors.append(f"[{qid}] MSQ msq_answers {msq_ans} contains invalid option")

    elif q_type == "NAT":
        if q.get("options") is not None:
            errors.append(f"[{qid}] NAT must have options=None")
        # Verify numeric answer (supports integer, float, negative, or range like '1.90 to 1.98')
        ans_str = str(q["answer"]).strip()
        if not re.match(r"^-?\d+(\.\d+)?(\s*to\s*-?\d+(\.\d+)?)?$", ans_str):
            errors.append(f"[{qid}] NAT answer '{ans_str}' is not a valid numeric value or range")

    # URL sanity check if present
    ref_url = q.get("reference_url")
    if ref_url is not None:
        if not isinstance(ref_url, str) or not ref_url.startswith("https://"):
            errors.append(f"[{qid}] reference_url must be a valid https:// URL or None")

    return errors


def validate_bank(questions: list[dict[str, Any]]) -> list[str]:
    """Validate an entire question bank for schema correctness and duplicate IDs/hashes."""
    errors: list[str] = []
    seen_ids: set[str] = set()
    seen_hashes: dict[str, str] = {}

    for q in questions:
        qid = q.get("id", "<missing>")
        if qid in seen_ids:
            errors.append(f"[{qid}] Duplicate question ID")
        seen_ids.add(qid)

        q_errors = validate_question(q)
        errors.extend(q_errors)

        q_hash = compute_question_hash(q.get("q", ""))
        if q_hash in seen_hashes:
            errors.append(f"[{qid}] Exact duplicate question text of [{seen_hashes[q_hash]}]")
        else:
            seen_hashes[q_hash] = qid

    return errors
