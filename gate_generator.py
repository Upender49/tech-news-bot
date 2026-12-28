"""gate_generator.py — Self-Verifying Parametric GATE 2027 CSE & GA Question Generator.

Generates tens of thousands of mathematically verified, non-repeating GATE CSE and
General Aptitude questions across all 10 official CS sections + all 4 GA areas.

Every numerical, algorithmic, simulation, FD-closure, scheduling, paging, cache,
networking, and aptitude answer is computed directly in Python so answers and
step-by-step explanations are provably consistent and accurate.

All generated questions:
- Strictly map to official GATE 2027 CSE syllabus (subject, topic, subtopic)
- Are labeled "GATE-STYLE PRACTICE QUESTION" (never fabricated PYQs)
- Carry deterministic parameter-hashed IDs: gen_<archetype>_<8hex>
- Pass gate_validator.validate_question()
"""

from __future__ import annotations

import hashlib
import math
import random
import struct
from collections import deque
from typing import Any, Callable

from gate_syllabus import CS_SECTIONS, GENERAL_APTITUDE_SUBJECT
from gate_validator import validate_question


def _make_id(archetype: str, params: tuple[Any, ...]) -> str:
    raw = f"{archetype}|{'|'.join(str(p) for p in params)}"
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:10]
    return f"gen_{archetype}_{digest}"


def _build_mcq(
    rng: random.Random,
    correct_text: str,
    distractors: list[str],
) -> tuple[dict[str, str], str]:
    """Assemble 4 distinct options A-D and return (options_dict, correct_letter)."""
    uniq_dist: list[str] = []
    for d in distractors:
        if d != correct_text and d not in uniq_dist:
            uniq_dist.append(d)
    if len(uniq_dist) < 3:
        raise ValueError("Need at least 3 distinct distractors")
    chosen = [correct_text] + uniq_dist[:3]
    rng.shuffle(chosen)
    letters = ["A", "B", "C", "D"]
    opts = dict(zip(letters, chosen))
    ans = letters[chosen.index(correct_text)]
    return opts, ans


def _euler_totient(n: int) -> int:
    result = n
    temp = n
    p = 2
    while p * p <= temp:
        if temp % p == 0:
            while temp % p == 0:
                temp //= p
            result -= result // p
        p += 1
    if temp > 1:
        result -= result // temp
    return result


# ==============================================================================
# SECTION 1: ENGINEERING MATHEMATICS
# ==============================================================================


def gen_em_euler_totient(rng: random.Random) -> dict[str, Any]:
    n = rng.choice([
        18, 20, 28, 30, 32, 36, 40, 42, 45, 48, 50, 54, 56, 60, 64, 70, 72,
        75, 80, 84, 90, 96, 100, 108, 120, 125, 128, 144, 150, 160, 180, 200,
    ])
    variant = rng.choice(["generators", "order"])
    if variant == "generators":
        ans = _euler_totient(n)
        return {
            "id": _make_id("em_euler_totient", (variant, n)),
            "archetype": "em_euler_totient",
            "subject": "Engineering Mathematics",
            "topic": "Discrete Mathematics",
            "subtopic": "Groups",
            "concept": f"Number of generators of cyclic group Z_{n} via Euler totient",
            "type": "NAT",
            "marks": 1,
            "difficulty": "intermediate",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": f"How many distinct GENERATORS does the cyclic group (Z_{n}, +_{n}) have?",
            "options": None,
            "answer": str(ans),
            "explanation": (
                f"In the cyclic group (Z_{n}, +_{n}), an element a generates Z_{n} iff gcd(a, {n}) = 1.\n"
                f"The count of such elements is Euler's totient function phi({n}) = {ans}."
            ),
            "trap": "Do not subtract 1 for element 1 — gcd(1, n) = 1 so 1 is always a generator.",
            "takeaway": "Cyclic group Z_n has exactly phi(n) distinct generators.",
            "is_big_concept": False,
        }
    else:
        a = rng.randint(2, n - 1)
        g = math.gcd(a, n)
        order = n // g
        return {
            "id": _make_id("em_euler_totient", (variant, n, a)),
            "archetype": "em_euler_totient",
            "subject": "Engineering Mathematics",
            "topic": "Discrete Mathematics",
            "subtopic": "Groups",
            "concept": f"Order of element {a} in additive cyclic group Z_{n}",
            "type": "NAT",
            "marks": 1,
            "difficulty": "foundation",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": f"What is the ORDER of the element {a} in the additive cyclic group (Z_{n}, +_{n})?",
            "options": None,
            "answer": str(order),
            "explanation": (
                f"In (Z_n, +_n), order(a) = n / gcd(a, n).\n"
                f"Here gcd({a}, {n}) = {g}, so order({a}) = {n} / {g} = {order}."
            ),
            "trap": "The order of an element always divides |G| = n by Lagrange's theorem.",
            "takeaway": "order(a) in (Z_n, +_n) is n / gcd(a, n).",
            "is_big_concept": False,
        }


def gen_em_planar_edges(rng: random.Random) -> dict[str, Any]:
    girth = rng.choice([3, 4, 5])
    v = rng.randint(8, 45)
    # Euler: V - E + F = 2 and g*F <= 2*E => E <= g*(V - 2) // (g - 2)
    max_e = (girth * (v - 2)) // (girth - 2)
    return {
        "id": _make_id("em_planar_edges", (v, girth)),
        "archetype": "em_planar_edges",
        "subject": "Engineering Mathematics",
        "topic": "Discrete Mathematics",
        "subtopic": "Graph connectivity",
        "concept": f"Euler planar graph edge bound with girth >= {girth}",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"Let G be a simple connected planar graph with {v} vertices in which every face is bounded "
            f"by at least {girth} edges. What is the MAXIMUM possible number of edges in G?"
        ),
        "options": None,
        "answer": str(max_e),
        "explanation": (
            f"1. Euler's formula: V - E + F = 2 => F = E - {v} + 2 = E - {v - 2}.\n"
            f"2. Handshaking on faces: {girth}F <= 2E.\n"
            f"3. Substituting F: {girth}(E - {v - 2}) <= 2E => {girth - 2}E <= {girth * (v - 2)} => E <= {girth * (v - 2)} / {girth - 2}.\n"
            f"Taking floor gives maximum E = {max_e}."
        ),
        "trap": f"Only use E <= 3V - 6 when girth >= 3; for girth >= {girth}, derive from {girth}F <= 2E.",
        "takeaway": "Planar graph with girth >= g satisfies E <= floor(g(V - 2)/(g - 2)).",
        "is_big_concept": False,
    }


def gen_em_relations_count(rng: random.Random) -> dict[str, Any]:
    n = rng.choice([3, 4, 5, 6])
    kind = rng.choice([
        ("reflexive and symmetric", 2 ** (n * (n - 1) // 2), "diagonal fixed to 1; n(n-1)/2 off-diagonal pairs have 2 choices each => 2^(n(n-1)/2)"),
        ("irreflexive and symmetric", 2 ** (n * (n - 1) // 2), "diagonal fixed to 0; n(n-1)/2 off-diagonal pairs have 2 choices each => 2^(n(n-1)/2)"),
        ("reflexive and antisymmetric", 3 ** (n * (n - 1) // 2), "diagonal fixed to 1; each off-diagonal pair has 3 choices {(0,0),(0,1),(1,0)} => 3^(n(n-1)/2)"),
        ("asymmetric", 3 ** (n * (n - 1) // 2), "diagonal must be 0; each off-diagonal pair has 3 choices {(0,0),(0,1),(1,0)} => 3^(n(n-1)/2)"),
        ("reflexive", 2 ** (n * n - n), "n diagonal entries fixed to 1; remaining n^2 - n entries are free => 2^(n^2 - n)"),
    ])
    label, ans, formula_desc = kind
    # Keep numbers manageable for NAT (n=6 with 3^15 is huge -> cap n)
    if ans > 1000000:
        n = 4
        return gen_em_relations_count(random.Random(rng.randint(1, 999999)))
    return {
        "id": _make_id("em_relations_count", (label, n)),
        "archetype": "em_relations_count",
        "subject": "Engineering Mathematics",
        "topic": "Discrete Mathematics",
        "subtopic": "Relations",
        "concept": f"Counting {label} binary relations on a finite set",
        "type": "NAT",
        "marks": 1,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"How many binary relations on a set A with {n} elements are {label.upper()}?",
        "options": None,
        "answer": str(ans),
        "explanation": f"Represent the relation as an {n}x{n} Boolean matrix:\n{formula_desc}.\nFor n = {n}, the count is {ans}.",
        "trap": "Antisymmetric allows (a,a) on the diagonal, whereas asymmetric forbids all diagonal entries.",
        "takeaway": "Count relations cleanly via constrained entries of the n x n adjacency matrix.",
        "is_big_concept": False,
    }


def gen_em_genfunc_coeff(rng: random.Random) -> dict[str, Any]:
    k = rng.randint(2, 6)
    r = rng.randint(4, 14)
    c = rng.choice([1, 2])
    ans = math.comb(r + k - 1, k - 1) * (c ** r)
    expr = f"(1 - x)^(-{k})" if c == 1 else f"(1 - {c}x)^(-{k})"
    return {
        "id": _make_id("em_genfunc_coeff", (k, r, c)),
        "archetype": "em_genfunc_coeff",
        "subject": "Engineering Mathematics",
        "topic": "Discrete Mathematics",
        "subtopic": "Generating functions",
        "concept": f"Generalized binomial coefficient extraction from {expr}",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"What is the coefficient of x^{r} in the formal power series expansion of {expr}?",
        "options": None,
        "answer": str(ans),
        "explanation": (
            f"Using (1 - cx)^(-k) = sum_{{n>=0}} C(n + k - 1, k - 1) * c^n * x^n:\n"
            f"Here k = {k}, n = {r}, c = {c}.\n"
            f"Coefficient = C({r + k - 1}, {k - 1}) * {c}^{r} = {math.comb(r + k - 1, k - 1)} * {c ** r} = {ans}."
        ),
        "trap": "Always add k - 1 (not k) to n in the upper index of the binomial coefficient.",
        "takeaway": "[x^n](1 - cx)^(-k) = C(n + k - 1, k - 1) * c^n.",
        "is_big_concept": True,
    }


def gen_em_recurrence(rng: random.Random) -> dict[str, Any]:
    c1 = rng.randint(1, 4)
    c2 = rng.choice([-2, -1, 1, 2, 3])
    a0 = rng.randint(0, 3)
    a1 = rng.randint(1, 5)
    target = rng.randint(5, 8)
    seq = [a0, a1]
    for _ in range(2, target + 1):
        seq.append(c1 * seq[-1] + c2 * seq[-2])
    ans = seq[target]
    sign2 = f"+ {c2}" if c2 > 0 else f"- {abs(c2)}"
    return {
        "id": _make_id("em_recurrence", (c1, c2, a0, a1, target)),
        "archetype": "em_recurrence",
        "subject": "Engineering Mathematics",
        "topic": "Discrete Mathematics",
        "subtopic": "Recurrence relations",
        "concept": "Evaluating linear homogeneous recurrence relations",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A sequence satisfies the recurrence a_n = {c1}*a_(n-1) {sign2}*a_(n-2) for n >= 2, "
            f"with initial conditions a_0 = {a0} and a_1 = {a1}. What is the value of a_{target}?"
        ),
        "options": None,
        "answer": str(ans),
        "explanation": (
            "Computing iteratively from base cases:\n"
            + ", ".join(f"a_{i}={val}" for i, val in enumerate(seq))
            + f".\nHence a_{target} = {ans}."
        ),
        "trap": "Track index carefully (starting at a_0, not a_1) to avoid off-by-one errors.",
        "takeaway": "For small n in GATE NATs, direct iteration is faster and less error-prone than solving characteristic roots.",
        "is_big_concept": False,
    }


def gen_em_matrix_eigen_poly(rng: random.Random) -> dict[str, Any]:
    eigs = [rng.randint(-4, 5) for _ in range(3)]
    a = rng.choice([1, 2])
    b = rng.randint(-3, 3)
    c = rng.randint(-3, 4)
    ask = rng.choice(["determinant", "trace"])
    poly_eigs = [a * (l ** 2) + b * l + c for l in eigs]
    ans = math.prod(poly_eigs) if ask == "determinant" else sum(poly_eigs)
    poly_str = f"{'' if a == 1 else str(a)}A^2 {'+' if b >= 0 else '-'} {abs(b)}A {'+' if c >= 0 else '-'} {abs(c)}I"
    return {
        "id": _make_id("em_matrix_eigen_poly", (tuple(eigs), a, b, c, ask)),
        "archetype": "em_matrix_eigen_poly",
        "subject": "Engineering Mathematics",
        "topic": "Linear Algebra",
        "subtopic": "Eigenvalues",
        "concept": f"Spectral mapping theorem for {ask} of a matrix polynomial",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"Let A be a 3 x 3 real matrix whose eigenvalues are {eigs[0]}, {eigs[1]}, and {eigs[2]}. "
            f"What is the {ask.upper()} of the matrix B = {poly_str}?"
        ),
        "options": None,
        "answer": str(ans),
        "explanation": (
            f"By the Spectral Mapping Theorem, if λ is an eigenvalue of A, then f(λ) = {a}λ^2 + ({b})λ + ({c}) is an eigenvalue of B.\n"
            f"Eigenvalues of B: {poly_eigs}.\n"
            + (
                f"det(B) = product of eigenvalues = {poly_eigs[0]} * {poly_eigs[1]} * {poly_eigs[2]} = {ans}."
                if ask == "determinant"
                else f"trace(B) = sum of eigenvalues = {poly_eigs[0]} + {poly_eigs[1]} + {poly_eigs[2]} = {ans}."
            )
        ),
        "trap": "Remember the identity term cI adds c (not c*0) to every eigenvalue.",
        "takeaway": "det(f(A)) = prod f(λ_i) and trace(f(A)) = sum f(λ_i).",
        "is_big_concept": True,
    }


def gen_em_calculus_extrema(rng: random.Random) -> dict[str, Any]:
    # Construct f'(x) = 3(x - r1)(x - r2) = 3x^2 - 3(r1+r2)x + 3*r1*r2
    # => f(x) = x^3 - (3/2)(r1+r2)x^2 + 3*r1*r2*x + d (choose r1+r2 even for integer coeffs)
    r1 = rng.randint(1, 4)
    r2 = r1 + rng.choice([2, 4])
    b = -3 * (r1 + r2) // 2
    c = 3 * r1 * r2
    d = rng.randint(1, 20)
    lo = 0
    hi = r2 + rng.randint(1, 3)
    ask = rng.choice(["MAXIMUM", "MINIMUM"])
    f = lambda x: x ** 3 + b * (x ** 2) + c * x + d
    pts = [lo, r1, r2, hi]
    vals = {x: f(x) for x in pts}
    ans = max(vals.values()) if ask == "MAXIMUM" else min(vals.values())
    return {
        "id": _make_id("em_calculus_extrema", (r1, r2, d, hi, ask)),
        "archetype": "em_calculus_extrema",
        "subject": "Engineering Mathematics",
        "topic": "Calculus",
        "subtopic": "Maxima and minima",
        "concept": "Closed-interval extreme value theorem for polynomials",
        "type": "NAT",
        "marks": 2,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"Consider f(x) = x^3 - {abs(b)}x^2 + {c}x + {d} on the closed interval [{lo}, {hi}]. "
            f"What is the global {ask} value of f(x) on [{lo}, {hi}]?"
        ),
        "options": None,
        "answer": str(ans),
        "explanation": (
            f"1. f'(x) = 3x^2 - {2 * abs(b)}x + {c} = 3(x - {r1})(x - {r2}) => critical points at x = {r1}, {r2}.\n"
            f"2. Evaluate at endpoints and critical points: "
            + ", ".join(f"f({x})={vals[x]}" for x in pts)
            + f".\n3. Global {ask.lower()} = {ans}."
        ),
        "trap": "Always check the boundary endpoints along with interior critical points on closed intervals.",
        "takeaway": "Global extrema on [a, b] occur at critical points or endpoints.",
        "is_big_concept": False,
    }


def gen_em_bayes_test(rng: random.Random) -> dict[str, Any]:
    prev_pct = rng.choice([0.5, 1.0, 2.0, 4.0, 5.0, 10.0])
    tpr_pct = rng.choice([85, 90, 92, 95, 96, 98, 99])
    fpr_pct = rng.choice([1, 2, 4, 5, 8, 10])
    p_d = prev_pct / 100.0
    tpr = tpr_pct / 100.0
    fpr = fpr_pct / 100.0
    post = (tpr * p_d) / (tpr * p_d + fpr * (1.0 - p_d)) * 100.0
    ans = round(post, 2)
    return {
        "id": _make_id("em_bayes_test", (prev_pct, tpr_pct, fpr_pct)),
        "archetype": "em_bayes_test",
        "subject": "Engineering Mathematics",
        "topic": "Probability and Statistics",
        "subtopic": "Bayes' theorem",
        "concept": "Posterior probability under low base-rate prevalence",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"An intrusion detector flags malicious packets with {tpr_pct}% sensitivity (true positive rate) "
            f"and {fpr_pct}% false positive rate. If {prev_pct}% of all network packets are actually malicious, "
            f"what is the probability (in %, rounded to 2 decimal places) that a flagged packet is truly malicious?"
        ),
        "options": None,
        "answer": f"{ans:.2f}",
        "explanation": (
            f"P(M) = {p_d}, P(~M) = {1 - p_d:.4f}, P(F|M) = {tpr}, P(F|~M) = {fpr}.\n"
            f"P(M|F) = ({tpr}*{p_d}) / ({tpr}*{p_d} + {fpr}*{1 - p_d:.4f}) = {tpr * p_d:.6f} / {tpr * p_d + fpr * (1 - p_d):.6f} = {ans:.2f}%."
        ),
        "trap": "Do not confuse P(Flag | Malicious) with P(Malicious | Flag) — base rate fallacy.",
        "takeaway": "Bayes' theorem weights sensitivity by prior prevalence against false alarms on the majority class.",
        "is_big_concept": False,
    }


def gen_em_variance_linear(rng: random.Random) -> dict[str, Any]:
    vx = rng.randint(2, 12)
    vy = rng.randint(2, 12)
    a = rng.randint(2, 6)
    b = rng.choice([-5, -4, -3, -2, 2, 3, 4, 5])
    c = rng.randint(1, 25)
    ans = (a ** 2) * vx + (b ** 2) * vy
    sign_b = f"+ {b}" if b > 0 else f"- {abs(b)}"
    return {
        "id": _make_id("em_variance_linear", (vx, vy, a, b, c)),
        "archetype": "em_variance_linear",
        "subject": "Engineering Mathematics",
        "topic": "Probability and Statistics",
        "subtopic": "Random variables",
        "concept": "Variance of linear combinations of independent random variables",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"Let X and Y be two INDEPENDENT random variables with Var(X) = {vx} and Var(Y) = {vy}. "
            f"What is Var({a}X {sign_b}Y + {c})?"
        ),
        "options": None,
        "answer": str(ans),
        "explanation": (
            f"For independent X, Y: Var(aX + bY + c) = a^2*Var(X) + b^2*Var(Y).\n"
            f"Var(Z) = ({a})^2 * {vx} + ({b})^2 * {vy} + 0 = {a ** 2 * vx} + {b ** 2 * vy} = {ans}."
        ),
        "trap": "Negative coefficients are SQUARED (never subtracted), and additive constants have zero variance.",
        "takeaway": "Var(aX + bY + c) = a^2 Var(X) + b^2 Var(Y) for independent random variables.",
        "is_big_concept": False,
    }


# ==============================================================================
# SECTION 2: DIGITAL LOGIC
# ==============================================================================


def gen_dl_ieee754(rng: random.Random) -> dict[str, Any]:
    sign = rng.choice([-1.0, 1.0])
    mantissa_eighths = rng.choice([9, 10, 11, 12, 13, 14, 15])  # 1.125 to 1.875
    exp = rng.choice([-1, 0, 1, 2, 3, 4])
    val = sign * (mantissa_eighths / 8.0) * (2.0 ** exp)
    hex_str = "0x" + struct.pack(">f", val).hex().upper()
    ans_str = f"{val:g}"
    bits = f"{int(hex_str, 16):032b}"
    s_bit = bits[0]
    e_val = int(bits[1:9], 2)
    return {
        "id": _make_id("dl_ieee754", (hex_str,)),
        "archetype": "dl_ieee754",
        "subject": "Digital Logic",
        "topic": "Number Representation and Arithmetic",
        "subtopic": "Floating-point representation",
        "concept": "Decoding 32-bit IEEE 754 single-precision floating point",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"The 32-bit IEEE 754 single-precision floating-point representation of a number in hex is {hex_str}. What is its exact decimal value?",
        "options": None,
        "answer": ans_str,
        "explanation": (
            f"Binary of {hex_str}: {s_bit} {bits[1:9]} {bits[9:]}.\n"
            f"1. Sign bit S = {s_bit} ({'negative' if s_bit == '1' else 'positive'}).\n"
            f"2. Biased exponent = {e_val} => E = {e_val} - 127 = {e_val - 127}.\n"
            f"3. Value = (-1)^{s_bit} * ({mantissa_eighths / 8.0}) * 2^({e_val - 127}) = {ans_str}."
        ),
        "trap": "Do not forget the implicit leading '1.' before the mantissa for normalized IEEE 754 numbers.",
        "takeaway": "Normalized IEEE 754 single-precision value is (-1)^S * (1.M) * 2^(E - 127).",
        "is_big_concept": False,
    }


def gen_dl_ripple_counter(rng: random.Random) -> dict[str, Any]:
    bits = rng.choice([3, 4, 5, 6, 8])
    tpd = rng.choice([10, 12, 15, 20, 25, 40, 50])
    # Choose pairs giving clean MHz frequency: 1000 / (bits * tpd)
    total_ns = bits * tpd
    f_mhz = round(1000.0 / total_ns, 2)
    ans_str = f"{f_mhz:g}"
    return {
        "id": _make_id("dl_ripple_counter", (bits, tpd)),
        "archetype": "dl_ripple_counter",
        "subject": "Digital Logic",
        "topic": "Digital Circuits",
        "subtopic": "Sequential circuit design",
        "concept": "Maximum operating clock frequency of an n-bit asynchronous ripple counter",
        "type": "NAT",
        "marks": 1,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A {bits}-bit asynchronous (ripple) counter uses {bits} identical flip-flops, each with a "
            f"propagation delay of {tpd} ns. What is the MAXIMUM reliable clock frequency (in MHz, rounded to 2 decimal places)?"
        ),
        "options": None,
        "answer": ans_str,
        "explanation": (
            f"Worst-case ripple delay T_min = n * t_pd = {bits} * {tpd} ns = {total_ns} ns.\n"
            f"Maximum clock frequency f_max = 1 / ({total_ns} * 10^-9 s) = 1000 / {total_ns} MHz = {ans_str} MHz."
        ),
        "trap": "In a synchronous counter T_min = t_pd (1 flip-flop), whereas in a ripple counter T_min = n * t_pd.",
        "takeaway": "Asynchronous ripple counter delay scales linearly with bit-width n.",
        "is_big_concept": False,
    }


def gen_dl_radix_equation(rng: random.Random) -> dict[str, Any]:
    # (12)_r + (23)_r = (35)_r is always true; use multiplication or quadratic:
    # Let roots be x1, x2 in base r: x^2 - (x1+x2)x + (x1*x2) = 0
    # Write coefficients in base r where digits < r!
    r = rng.randint(6, 15)
    x1 = rng.randint(2, r - 2)
    x2 = rng.randint(2, r - 2)
    b_val = x1 + x2
    c_val = x1 * x2
    # Express b_val and c_val in base r
    def to_base(val: int, base: int) -> str:
        digits = "0123456789ABCDEF"
        if val == 0:
            return "0"
        out = []
        while val:
            out.append(digits[val % base])
            val //= base
        return "".join(reversed(out))

    b_str = to_base(b_val, r)
    c_str = to_base(c_val, r)
    # Only use if at least one of b_str or c_str has >= 2 digits so r is uniquely determined
    if len(b_str) < 2 and len(c_str) < 2:
        r = max(r, 7)
        x1, x2 = r - 2, r - 3
        b_str = to_base(x1 + x2, r)
        c_str = to_base(x1 * x2, r)
    return {
        "id": _make_id("dl_radix_equation", (r, x1, x2)),
        "archetype": "dl_radix_equation",
        "subject": "Digital Logic",
        "topic": "Number Representation and Arithmetic",
        "subtopic": "Number representation",
        "concept": "Determining unknown number-system base from polynomial roots",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"The quadratic equation x^2 - ({b_str})_r * x + ({c_str})_r = 0 has roots x = {x1} and x = {x2} "
            f"(written in base r). What is the base (radix) r?"
        ),
        "options": None,
        "answer": str(r),
        "explanation": (
            f"By Vieta's formulas:\n"
            f"Sum of roots = {x1} + {x2} = {x1 + x2} (decimal) = ({b_str})_r.\n"
            f"Product of roots = {x1} * {x2} = {x1 * x2} (decimal) = ({c_str})_r.\n"
            f"Solving the positional base-r equation gives r = {r}."
        ),
        "trap": "Check that every digit appearing in the equation is strictly less than the computed radix r.",
        "takeaway": "Expand positional base-r notation into base-10 polynomials using Vieta's relations.",
        "is_big_concept": False,
    }


def gen_dl_boolean_props(rng: random.Random) -> dict[str, Any]:
    n = rng.choice([2, 3, 4])
    ask = rng.choice(["total", "self_dual", "symmetric"])
    if ask == "total" and n <= 3:
        ans = 2 ** (2 ** n)
        desc = f"2^(2^{n}) = 2^{2 ** n} = {ans}"
        q_text = f"How many distinct Boolean functions can be formed using {n} Boolean variables?"
    elif ask == "self_dual" and n <= 4:
        ans = 2 ** (2 ** (n - 1))
        desc = f"2^(2^({n}-1)) = 2^{2 ** (n - 1)} = {ans}"
        q_text = f"How many SELF-DUAL Boolean functions exist on {n} Boolean variables?"
    else:
        ans = 2 ** (n + 1)
        desc = f"2^({n}+1) = {ans} (output depends only on Hamming weight 0..{n})"
        q_text = f"How many SYMMETRIC Boolean functions exist on {n} Boolean variables?"
    return {
        "id": _make_id("dl_boolean_props", (ask, n)),
        "archetype": "dl_boolean_props",
        "subject": "Digital Logic",
        "topic": "Boolean Algebra and Minimization",
        "subtopic": "Boolean algebra",
        "concept": f"Counting {ask} Boolean functions on {n} variables",
        "type": "NAT",
        "marks": 1,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": q_text,
        "options": None,
        "answer": str(ans),
        "explanation": f"Formula for n = {n}: {desc}.",
        "trap": "Symmetric functions depend only on the number of 1s (n+1 weights), NOT on self-duality.",
        "takeaway": "On n variables: total = 2^(2^n), self-dual = 2^(2^(n-1)), symmetric = 2^(n+1).",
        "is_big_concept": False,
    }


# ==============================================================================
# SECTION 3: COMPUTER ORGANIZATION AND ARCHITECTURE
# ==============================================================================


def gen_coa_cache_fields(rng: random.Random) -> dict[str, Any]:
    addr_bits = rng.choice([28, 32, 36, 40, 48])
    cache_kb = rng.choice([16, 32, 64, 128, 256, 512])
    block_b = rng.choice([16, 32, 64, 128])
    assoc = rng.choice([1, 2, 4, 8, 16])
    offset_bits = int(math.log2(block_b))
    num_blocks = (cache_kb * 1024) // block_b
    num_sets = num_blocks // assoc
    index_bits = int(math.log2(num_sets))
    tag_bits = addr_bits - index_bits - offset_bits
    ask = rng.choice(["tag_bits", "tag_dir_kb"])
    assoc_label = "direct-mapped" if assoc == 1 else f"{assoc}-way set-associative"

    if ask == "tag_bits":
        return {
            "id": _make_id("coa_cache_fields", (ask, addr_bits, cache_kb, block_b, assoc)),
            "archetype": "coa_cache_fields",
            "subject": "Computer Organization and Architecture",
            "topic": "Memory Organization",
            "subtopic": "Cache memory mapping",
            "concept": "Address decomposition into Tag, Set Index, and Block Offset",
            "type": "NAT",
            "marks": 2,
            "difficulty": "gate",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": (
                f"A {assoc_label} cache of size {cache_kb} KB has a block size of {block_b} bytes. "
                f"The CPU uses {addr_bits}-bit byte-addressable physical addresses. "
                f"How many bits are required for the CACHE TAG field?"
            ),
            "options": None,
            "answer": str(tag_bits),
            "explanation": (
                f"1. Block offset = log2({block_b}) = {offset_bits} bits.\n"
                f"2. Total blocks = ({cache_kb} KB) / ({block_b} B) = {num_blocks}.\n"
                f"3. Number of sets = {num_blocks} / {assoc} = {num_sets} => Index = {index_bits} bits.\n"
                f"4. Tag = {addr_bits} - ({index_bits} + {offset_bits}) = {tag_bits} bits."
            ),
            "trap": "Increasing associativity k decreases set index bits by log2(k) and increases tag bits by log2(k).",
            "takeaway": "Physical Address Bits = Tag + Set Index + Block Offset.",
            "is_big_concept": True,
        }
    else:
        total_tag_bits = num_blocks * tag_bits
        # Express in bits or bytes (clean integer bytes since num_blocks >= 128 is divisible by 8)
        tag_bytes = total_tag_bits // 8
        return {
            "id": _make_id("coa_cache_fields", (ask, addr_bits, cache_kb, block_b, assoc)),
            "archetype": "coa_cache_fields",
            "subject": "Computer Organization and Architecture",
            "topic": "Memory Organization",
            "subtopic": "Cache memory mapping",
            "concept": "Tag directory overhead calculation in set-associative cache",
            "type": "NAT",
            "marks": 2,
            "difficulty": "gate",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": (
                f"A {assoc_label} cache of data capacity {cache_kb} KB uses {block_b}-byte blocks and "
                f"{addr_bits}-bit physical addresses. Ignoring valid/dirty bits, what is the TOTAL size "
                f"of the tag directory (in BYTES)?"
            ),
            "options": None,
            "answer": str(tag_bytes),
            "explanation": (
                f"1. Offset = {offset_bits} bits, Blocks = {num_blocks}, Sets = {num_sets} => Index = {index_bits} bits.\n"
                f"2. Tag per block = {addr_bits} - {index_bits} - {offset_bits} = {tag_bits} bits.\n"
                f"3. Tag directory = {num_blocks} blocks * {tag_bits} bits / 8 = {tag_bytes} bytes."
            ),
            "trap": "Multiply tag bits by TOTAL blocks (sets * associativity), not just the number of sets.",
            "takeaway": "Tag Directory Size = Total Cache Blocks * Tag Bits per Block.",
            "is_big_concept": True,
        }


def gen_coa_amat(rng: random.Random) -> dict[str, Any]:
    t1 = rng.choice([1, 2, 3, 4])
    h1_pct = rng.choice([80, 85, 90, 92, 95])
    t2 = rng.choice([8, 10, 12, 15, 20])
    h2_pct = rng.choice([75, 80, 85, 90])
    tm = rng.choice([60, 80, 100, 120, 150])
    m1 = (100 - h1_pct) / 100.0
    m2 = (100 - h2_pct) / 100.0
    amat = t1 + m1 * (t2 + m2 * tm)
    ans = round(amat, 2)
    return {
        "id": _make_id("coa_amat", (t1, h1_pct, t2, h2_pct, tm)),
        "archetype": "coa_amat",
        "subject": "Computer Organization and Architecture",
        "topic": "Memory Organization",
        "subtopic": "Memory performance",
        "concept": "Two-level hierarchical cache Average Memory Access Time (AMAT)",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A hierarchical (serial) memory system has L1 cache (access time {t1} ns, hit rate {h1_pct}%), "
            f"L2 cache (access time {t2} ns, local hit rate {h2_pct}%), and main memory (access time {tm} ns). "
            f"What is the Average Memory Access Time (AMAT) in ns (rounded to 2 decimal places)?"
        ),
        "options": None,
        "answer": f"{ans:g}",
        "explanation": (
            f"AMAT = T_L1 + (1 - H_L1) * [T_L2 + (1 - H_L2) * T_mem]\n"
            f"= {t1} + {m1:.2f} * ({t2} + {m2:.2f} * {tm}) = {t1} + {m1:.2f} * {t2 + m2 * tm:.2f} = {ans:g} ns."
        ),
        "trap": "In serial lookup, L1 access time is paid on EVERY access, and L2 time is paid on every L1 miss.",
        "takeaway": "Serial 2-level AMAT = T1 + M1*(T2 + M2*T_mem).",
        "is_big_concept": False,
    }


def gen_coa_pipeline(rng: random.Random) -> dict[str, Any]:
    k = rng.choice([4, 5, 6])
    delays = [rng.choice([80, 100, 120, 140, 150, 160, 180, 200, 220]) for _ in range(k)]
    latch = rng.choice([10, 15, 20, 25])
    n_inst = rng.choice([100, 200, 500, 1000])
    tp = max(delays) + latch
    total_ns = ((k + n_inst - 1) * tp) / 1000.0
    ask = rng.choice(["total_ns", "speedup"])
    if ask == "total_ns":
        ans = round(total_ns, 2)
        return {
            "id": _make_id("coa_pipeline", (ask, tuple(delays), latch, n_inst)),
            "archetype": "coa_pipeline",
            "subject": "Computer Organization and Architecture",
            "topic": "I/O and Pipelining",
            "subtopic": "Instruction pipelining",
            "concept": "Pipelined execution time for N instructions with latch overhead",
            "type": "NAT",
            "marks": 2,
            "difficulty": "gate",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": (
                f"A {k}-stage pipeline has stage delays {delays} ps and inter-stage register delay {latch} ps. "
                f"Assuming no hazards, what is the total time (in NANOSECONDS, rounded to 2 decimal places) to execute {n_inst} instructions?"
            ),
            "options": None,
            "answer": f"{ans:g}",
            "explanation": (
                f"1. Pipeline clock cycle t_p = max{delays} + {latch} = {max(delays)} + {latch} = {tp} ps.\n"
                f"2. Total cycles for {n_inst} instructions = k + N - 1 = {k + n_inst - 1}.\n"
                f"3. Total time = {k + n_inst - 1} * {tp} ps = {(k + n_inst - 1) * tp} ps = {ans:g} ns."
            ),
            "trap": "Convert picoseconds to nanoseconds by dividing by 1000, and include (k - 1) fill cycles.",
            "takeaway": "Total pipeline time = (k + N - 1) * (max_stage_delay + latch_delay).",
            "is_big_concept": True,
        }
    else:
        non_pipe = sum(delays)
        speedup = round(non_pipe / tp, 2)
        return {
            "id": _make_id("coa_pipeline", (ask, tuple(delays), latch)),
            "archetype": "coa_pipeline",
            "subject": "Computer Organization and Architecture",
            "topic": "I/O and Pipelining",
            "subtopic": "Instruction pipelining",
            "concept": "Ideal asymptotic speedup of an unbalanced pipeline with latch overhead",
            "type": "NAT",
            "marks": 2,
            "difficulty": "intermediate",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": (
                f"A non-pipelined processor has {k} stages with delays {delays} ps. When pipelined with "
                f"inter-stage latch delay {latch} ps, what is the IDEAL SPEEDUP (for N -> infinity, rounded to 2 decimal places)?"
            ),
            "options": None,
            "answer": f"{speedup:.2f}",
            "explanation": (
                f"1. Non-pipelined cycle time T_seq = sum{delays} = {non_pipe} ps.\n"
                f"2. Pipelined cycle time T_pipe = max{delays} + {latch} = {tp} ps.\n"
                f"3. Ideal speedup = T_seq / T_pipe = {non_pipe} / {tp} = {speedup:.2f}."
            ),
            "trap": "Unbalanced stages plus latch overhead reduce ideal speedup strictly below k.",
            "takeaway": "Asymptotic pipeline speedup = sum(stage delays) / (max(stage delay) + latch delay).",
            "is_big_concept": False,
        }


def gen_coa_dma(rng: random.Random) -> dict[str, Any]:
    rate_mbps = rng.choice([2, 4, 5, 8, 10, 16, 20])
    word_bytes = rng.choice([2, 4, 8])
    steal_ns = rng.choice([25, 40, 50, 80, 100])
    words_per_s = (rate_mbps * 1_000_000) / word_bytes
    stall_pct = round(words_per_s * (steal_ns * 1e-9) * 100.0, 2)
    if stall_pct >= 95:
        steal_ns = 20
        stall_pct = round(words_per_s * (steal_ns * 1e-9) * 100.0, 2)
    return {
        "id": _make_id("coa_dma", (rate_mbps, word_bytes, steal_ns)),
        "archetype": "coa_dma",
        "subject": "Computer Organization and Architecture",
        "topic": "I/O and Pipelining",
        "subtopic": "DMA",
        "concept": "CPU bus-stall percentage under cycle-stealing DMA",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A peripheral transfers data at {rate_mbps} MB/s ({rate_mbps} * 10^6 bytes/s) using cycle-stealing DMA "
            f"in {word_bytes}-byte words. Each DMA word transfer steals {steal_ns} ns from the CPU. "
            f"What PERCENTAGE of CPU time is stalled by DMA (rounded to 2 decimal places)?"
        ),
        "options": None,
        "answer": f"{stall_pct:g}",
        "explanation": (
            f"1. Words/s = ({rate_mbps} * 10^6) / {word_bytes} = {int(words_per_s)}.\n"
            f"2. Time stolen per second = {int(words_per_s)} * {steal_ns} ns = {stall_pct / 100:.4f} s.\n"
            f"3. CPU stall percentage = {stall_pct:g}%."
        ),
        "trap": "Divide byte transfer rate by word size BEFORE multiplying by per-word steal time.",
        "takeaway": "DMA CPU stall fraction = (Data_Rate / Word_Size) * Steal_Time_Per_Word.",
        "is_big_concept": False,
    }


def gen_coa_expanding_opcode(rng: random.Random) -> dict[str, Any]:
    inst_bits = rng.choice([12, 16])
    reg_bits = rng.choice([3, 4]) if inst_bits == 12 else rng.choice([4, 5])
    # 2-address uses 2*reg_bits for operands, leaving op2_bits = inst_bits - 2*reg_bits
    op2_bits = inst_bits - 2 * reg_bits
    max_2addr = 2 ** op2_bits
    n2 = rng.randint(1, max_2addr - 2)
    free_2 = max_2addr - n2
    # Each free 2-addr opcode expands into 2^reg_bits 1-addr opcodes
    max_1addr = free_2 * (2 ** reg_bits)
    n1 = rng.randint(1, max_1addr - 1)
    # Remaining 1-addr opcodes expand into 2^reg_bits 0-addr opcodes
    max_0addr = (max_1addr - n1) * (2 ** reg_bits)
    return {
        "id": _make_id("coa_expanding_opcode", (inst_bits, reg_bits, n2, n1)),
        "archetype": "coa_expanding_opcode",
        "subject": "Computer Organization and Architecture",
        "topic": "Instructions and Control Unit",
        "subtopic": "Instruction sets",
        "concept": "Expanding opcode encoding capacity for 2-, 1-, and 0-address instructions",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A processor has {inst_bits}-bit fixed-length instructions and {2 ** reg_bits} general-purpose registers "
            f"({reg_bits}-bit register field). If it supports {n2} two-address instructions and {n1} one-address "
            f"instructions, what is the MAXIMUM number of zero-address instructions it can support?"
        ),
        "options": None,
        "answer": str(max_0addr),
        "explanation": (
            f"1. Total 2-address bit patterns = 2^({inst_bits} - 2*{reg_bits}) = {max_2addr}.\n"
            f"2. Free patterns after {n2} two-address instructions = {max_2addr} - {n2} = {free_2}.\n"
            f"3. Available 1-address patterns = {free_2} * 2^{reg_bits} = {max_1addr}.\n"
            f"4. Free patterns after {n1} one-address instructions = {max_1addr} - {n1} = {max_1addr - n1}.\n"
            f"5. Maximum 0-address instructions = {max_1addr - n1} * 2^{reg_bits} = {max_0addr}."
        ),
        "trap": "Each unused k-address prefix expands by a factor of 2^(operand_bits) at the (k-1)-address level.",
        "takeaway": "Total encoding space constraint: n2*2^(2r) + n1*2^r + n0 <= 2^(inst_bits).",
        "is_big_concept": False,
    }


# ==============================================================================
# SECTION 4: PROGRAMMING AND DATA STRUCTURES
# ==============================================================================


def gen_pds_2d_array(rng: random.Random) -> dict[str, Any]:
    rows = rng.randint(5, 20)
    cols = rng.randint(5, 20)
    elem_size = rng.choice([2, 4, 8])
    base = rng.choice([1000, 2000, 4000, 5000])
    i = rng.randint(1, rows - 1)
    j = rng.randint(1, cols - 1)
    order = rng.choice(["ROW-MAJOR", "COLUMN-MAJOR"])
    if order == "ROW-MAJOR":
        addr = base + (i * cols + j) * elem_size
        formula = f"Base + (i * cols + j) * size = {base} + ({i} * {cols} + {j}) * {elem_size}"
    else:
        addr = base + (j * rows + i) * elem_size
        formula = f"Base + (j * rows + i) * size = {base} + ({j} * {rows} + {i}) * {elem_size}"
    return {
        "id": _make_id("pds_2d_array", (rows, cols, elem_size, base, i, j, order)),
        "archetype": "pds_2d_array",
        "subject": "Programming and Data Structures",
        "topic": "Linear Data Structures",
        "subtopic": "Arrays",
        "concept": f"Memory address calculation in {order.lower()} 2D array layout",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A 0-indexed 2D array A[{rows}][{cols}] is stored in {order} order starting at base address {base}. "
            f"If each element occupies {elem_size} bytes, what is the memory address of A[{i}][{j}]?"
        ),
        "options": None,
        "answer": str(addr),
        "explanation": f"{order} formula (0-indexed):\n{formula} = {addr}.",
        "trap": "Row-major multiplies row index i by total COLUMNS; column-major multiplies column index j by total ROWS.",
        "takeaway": "Row-major: Base + (i*C + j)*S; Column-major: Base + (j*R + i)*S.",
        "is_big_concept": False,
    }


def gen_pds_catalan_trees(rng: random.Random) -> dict[str, Any]:
    n = rng.randint(3, 8)
    variant = rng.choice(["unlabeled", "labeled", "k_ary_leaves"])
    if variant == "unlabeled":
        ans = math.comb(2 * n, n) // (n + 1)
        return {
            "id": _make_id("pds_catalan_trees", (variant, n)),
            "archetype": "pds_catalan_trees",
            "subject": "Programming and Data Structures",
            "topic": "Non-Linear Data Structures",
            "subtopic": "Trees",
            "concept": "Counting unlabeled binary trees via Catalan numbers",
            "type": "NAT",
            "marks": 1,
            "difficulty": "intermediate",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": f"How many structurally distinct (unlabeled) binary trees exist with {n} nodes?",
            "options": None,
            "answer": str(ans),
            "explanation": f"Count = n-th Catalan number C({n}) = C({2 * n}, {n}) / ({n} + 1) = {math.comb(2 * n, n)} / {n + 1} = {ans}.",
            "trap": "Unlabeled binary trees equal C(n); labeled binary trees multiply by n!.",
            "takeaway": "Number of distinct BSTs on n keys = Number of unlabeled binary trees = C(n).",
            "is_big_concept": False,
        }
    elif variant == "labeled" and n <= 5:
        ans = (math.comb(2 * n, n) // (n + 1)) * math.factorial(n)
        return {
            "id": _make_id("pds_catalan_trees", (variant, n)),
            "archetype": "pds_catalan_trees",
            "subject": "Programming and Data Structures",
            "topic": "Non-Linear Data Structures",
            "subtopic": "Trees",
            "concept": "Counting labeled binary trees with n distinct keys",
            "type": "NAT",
            "marks": 1,
            "difficulty": "intermediate",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": f"How many distinct LABELED binary trees (not necessarily BSTs) can be formed using {n} distinct keys?",
            "options": None,
            "answer": str(ans),
            "explanation": f"Labeled binary trees = C({n}) * {n}! = {math.comb(2 * n, n) // (n + 1)} * {math.factorial(n)} = {ans}.",
            "trap": "For BSTs, labels are uniquely determined by shape (just C(n)); general labeled binary trees allow n! labelings per shape.",
            "takeaway": "Labeled binary trees = C(n) * n!; distinct BSTs = C(n).",
            "is_big_concept": False,
        }
    else:
        k = rng.choice([3, 4, 5, 6])
        internal = rng.randint(5, 30)
        leaves = (k - 1) * internal + 1
        return {
            "id": _make_id("pds_catalan_trees", ("k_ary_leaves", k, internal)),
            "archetype": "pds_catalan_trees",
            "subject": "Programming and Data Structures",
            "topic": "Non-Linear Data Structures",
            "subtopic": "Trees",
            "concept": "Leaf count in a strict (full) k-ary tree",
            "type": "NAT",
            "marks": 1,
            "difficulty": "foundation",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": f"In a strict (full) {k}-ary tree where every internal node has exactly {k} children, if there are {internal} internal nodes, how many LEAF nodes are present?",
            "options": None,
            "answer": str(leaves),
            "explanation": f"In a strict k-ary tree, L = (k - 1)*I + 1 = ({k} - 1)*{internal} + 1 = {leaves}.",
            "trap": "Do not confuse height with internal node count — L = (k-1)I + 1 holds for ANY shape of strict k-ary tree.",
            "takeaway": "Strict k-ary tree: Leaves L = (k - 1) * Internal + 1.",
            "is_big_concept": False,
        }


def gen_pds_c_recursion(rng: random.Random) -> dict[str, Any]:
    start_n = rng.randint(4, 7)
    thresh = rng.randint(2, start_n - 1)
    add_hi = rng.randint(1, 4)
    step_hi = rng.choice([1, 2])

    # Simulate exact C static-variable recursion in Python
    r_box = [0]

    def sim(n: int) -> int:
        if n <= 0:
            return 1
        if n > thresh:
            r_box[0] = n
            return sim(n - step_hi) + add_hi
        return sim(n - 1) + r_box[0]

    ans = sim(start_n)
    code = (
        "int f(int n) {\n"
        "    static int r = 0;\n"
        "    if (n <= 0) return 1;\n"
        f"    if (n > {thresh}) {{\n"
        "        r = n;\n"
        f"        return f(n - {step_hi}) + {add_hi};\n"
        "    }\n"
        "    return f(n - 1) + r;\n"
        "}"
    )
    return {
        "id": _make_id("pds_c_recursion", (start_n, thresh, add_hi, step_hi)),
        "archetype": "pds_c_recursion",
        "subject": "Programming and Data Structures",
        "topic": "C Programming",
        "subtopic": "Recursion",
        "concept": "Static variable persistence across recursive call stack unwinding in C",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"What value is returned by f({start_n}) in the following C function?\n```c\n{code}\n```",
        "options": None,
        "answer": str(ans),
        "explanation": (
            f"Because 'r' is static, all recursive activations share ONE variable in static storage.\n"
            f"During descent from n = {start_n} down to n <= {thresh}, the final assignment sets r = {r_box[0]}.\n"
            f"During stack unwinding, every 'f(n - 1) + r' frame adds the final value r = {r_box[0]}, yielding f({start_n}) = {ans}."
        ),
        "trap": "Never use the value 'r' held when a frame was CALLED — C evaluates '+ r' AFTER the recursive call returns.",
        "takeaway": "Static variables persist in data segment across recursive calls; post-recursion reads see the latest value.",
        "is_big_concept": False,
    }


def gen_pds_heap(rng: random.Random) -> dict[str, Any]:
    n = rng.choice([63, 100, 127, 200, 255, 500, 511, 1000, 1023, 2047])
    ask = rng.choice(["leaves", "min_in_maxheap_cmp", "height"])
    leaves = (n + 1) // 2
    if ask == "leaves":
        ans = leaves
        q_text = f"How many LEAF nodes are present in a complete binary heap containing {n} elements?"
        exp = f"In a complete binary tree of n nodes, leaves occupy indices floor(n/2)+1..n => ceil(n/2) = ceil({n}/2) = {leaves}."
    elif ask == "min_in_maxheap_cmp":
        ans = leaves - 1
        q_text = f"What is the MINIMUM number of element comparisons needed in the worst case to find the MINIMUM element in a binary max-heap of {n} distinct elements?"
        exp = f"The minimum must be among the ceil({n}/2) = {leaves} leaves. Finding the min of k elements takes k - 1 = {ans} comparisons."
    else:
        ans = int(math.floor(math.log2(n)))
        q_text = f"What is the HEIGHT (number of edges on the longest root-to-leaf path) of a binary heap with {n} elements?"
        exp = f"A complete binary tree with n nodes has height floor(log2(n)) = floor(log2({n})) = {ans}."
    return {
        "id": _make_id("pds_heap", (ask, n)),
        "archetype": "pds_heap",
        "subject": "Programming and Data Structures",
        "topic": "Non-Linear Data Structures",
        "subtopic": "Binary heaps",
        "concept": f"Structural properties of a complete binary heap ({ask})",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": q_text,
        "options": None,
        "answer": str(ans),
        "explanation": exp,
        "trap": "Height counts EDGES (root alone has height 0), and leaf count is ceil(n/2), not floor(n/2).",
        "takeaway": "Binary heap of n elements: height = floor(log2 n), leaves = ceil(n/2).",
        "is_big_concept": False,
    }


# ==============================================================================
# SECTION 5: ALGORITHMS
# ==============================================================================


def gen_algo_hash_probing(rng: random.Random) -> dict[str, Any]:
    size = rng.choice([7, 10, 11, 13])
    num_keys = rng.randint(5, min(size - 2, 8))
    keys = rng.sample(range(5, 95), num_keys)
    ht: list[int | None] = [None] * size
    trace: list[str] = []
    for k in keys:
        idx = k % size
        probes = [idx]
        while ht[idx] is not None:
            idx = (idx + 1) % size
            probes.append(idx)
        ht[idx] = k
        trace.append(f"{k} -> {'->'.join(map(str, probes))}")
    last_k = keys[-1]
    ans = ht.index(last_k)
    return {
        "id": _make_id("algo_hash_probing", (size, tuple(keys))),
        "archetype": "algo_hash_probing",
        "subject": "Algorithms",
        "topic": "Searching, Sorting, and Hashing",
        "subtopic": "Hashing",
        "concept": "Open addressing with linear probing collision trace",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"Keys {', '.join(map(str, keys))} are inserted in order into an empty hash table of size {size} "
            f"using h(k) = k mod {size} and LINEAR PROBING. At which slot index (0 to {size - 1}) is key {last_k} stored?"
        ),
        "options": None,
        "answer": str(ans),
        "explanation": "Probe trace:\n" + "\n".join(trace) + f"\nKey {last_k} is placed at index {ans}.",
        "trap": "Wrap around modulo table size when reaching slot (size - 1).",
        "takeaway": "Linear probing checks (h(k) + i) mod m for i = 0, 1, 2, ...",
        "is_big_concept": False,
    }


def gen_algo_master_theorem(rng: random.Random) -> dict[str, Any]:
    # T(n) = a T(n/b) + Theta(n^k * log^p n)
    cases = [
        (4, 2, 1, 0, "Θ(n²)", "Case 1: log_2(4) = 2 > k = 1 => Θ(n^2)", ["Θ(n log n)", "Θ(n² log n)", "Θ(n)"]),
        (8, 2, 2, 0, "Θ(n³)", "Case 1: log_2(8) = 3 > k = 2 => Θ(n^3)", ["Θ(n² log n)", "Θ(n³ log n)", "Θ(n²)"]),
        (9, 3, 1, 0, "Θ(n²)", "Case 1: log_3(9) = 2 > k = 1 => Θ(n^2)", ["Θ(n log n)", "Θ(n² log n)", "Θ(n^3)"]),
        (16, 4, 2, 0, "Θ(n² log n)", "Case 2: log_4(16) = 2 == k = 2, p = 0 => Θ(n^2 log n)", ["Θ(n²)", "Θ(n² log² n)", "Θ(n⁴)"]),
        (2, 2, 1, 1, "Θ(n log² n)", "Case 2: log_2(2) = 1 == k = 1, p = 1 => Θ(n log^(1+1) n)", ["Θ(n log n)", "Θ(n²)", "Θ(n)"]),
        (4, 2, 2, 1, "Θ(n² log² n)", "Case 2: log_2(4) = 2 == k = 2, p = 1 => Θ(n^2 log^2 n)", ["Θ(n² log n)", "Θ(n²)", "Θ(n³)"]),
        (3, 2, 2, 0, "Θ(n²)", "Case 3: log_2(3) ≈ 1.585 < k = 2 => Θ(n^2)", ["Θ(n^(log₂ 3))", "Θ(n² log n)", "Θ(n log n)"]),
        (2, 4, 1, 0, "Θ(n)", "Case 3: log_4(2) = 0.5 < k = 1 => Θ(n)", ["Θ(√n)", "Θ(n log n)", "Θ(√n log n)"]),
        (7, 2, 2, 0, "Θ(n^(log₂ 7))", "Case 1: log_2(7) ≈ 2.807 > k = 2 => Θ(n^(log₂ 7))", ["Θ(n²)", "Θ(n² log n)", "Θ(n³)"]),
        (27, 3, 3, 0, "Θ(n³ log n)", "Case 2: log_3(27) = 3 == k = 3, p = 0 => Θ(n^3 log n)", ["Θ(n³)", "Θ(n³ log² n)", "Θ(n⁹)"]),
        (4, 2, 3, 0, "Θ(n³)", "Case 3: log_2(4) = 2 < k = 3 => Θ(n^3)", ["Θ(n² log n)", "Θ(n³ log n)", "Θ(n²)"]),
        (8, 2, 3, 2, "Θ(n³ log³ n)", "Case 2: log_2(8) = 3 == k = 3, p = 2 => Θ(n^3 log^3 n)", ["Θ(n³ log² n)", "Θ(n³ log n)", "Θ(n³)"]),
    ]
    a, b, k, p, correct, exp, dists = rng.choice(cases)
    fn_str = f"n^{k}" if k > 1 else "n"
    if p == 1:
        fn_str += " log n"
    elif p > 1:
        fn_str += f" log^{p} n"
    opts, ans = _build_mcq(rng, correct, dists)
    return {
        "id": _make_id("algo_master_theorem", (a, b, k, p)),
        "archetype": "algo_master_theorem",
        "subject": "Algorithms",
        "topic": "Asymptotic Complexity",
        "subtopic": "Asymptotic worst-case time complexity",
        "concept": f"Extended Master Theorem solution for T(n) = {a}T(n/{b}) + Θ({fn_str})",
        "type": "MCQ",
        "marks": 1,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"What is the tight asymptotic solution to the recurrence T(n) = {a}T(n/{b}) + Θ({fn_str})?",
        "options": opts,
        "answer": ans,
        "explanation": f"Compare n^(log_b a) against f(n) = Θ({fn_str}):\n{exp}.",
        "trap": "In Case 2 with f(n) = Θ(n^(log_b a) * log^p n), increment the log exponent from p to p + 1.",
        "takeaway": "Master Theorem compares leaf work n^(log_b a) against root work f(n).",
        "is_big_concept": False,
    }


def gen_algo_mcm_dp(rng: random.Random) -> dict[str, Any]:
    dims = [rng.choice([5, 10, 15, 20, 25, 30, 40, 50]) for _ in range(5)]
    n = 4
    m = [[0] * (n + 1) for _ in range(n + 1)]
    for L in range(2, n + 1):
        for i in range(1, n - L + 2):
            j = i + L - 1
            m[i][j] = min(
                m[i][k] + m[k + 1][j] + dims[i - 1] * dims[k] * dims[j]
                for k in range(i, j)
            )
    ans = m[1][n]
    mats = ", ".join(f"A{i+1}({dims[i]}x{dims[i+1]})" for i in range(n))
    return {
        "id": _make_id("algo_mcm_dp", tuple(dims)),
        "archetype": "algo_mcm_dp",
        "subject": "Algorithms",
        "topic": "Algorithm Design Techniques",
        "subtopic": "Dynamic programming",
        "concept": "Matrix Chain Multiplication optimal parenthesization DP",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"Four matrices have dimensions {mats}. What is the MINIMUM number of scalar multiplications needed to compute A1 * A2 * A3 * A4?",
        "options": None,
        "answer": str(ans),
        "explanation": (
            f"Using MCM DP m[i,j] = min_k(m[i,k] + m[k+1,j] + p_(i-1)*p_k*p_j) with p = {dims}:\n"
            f"m[1,2]={m[1][2]}, m[2,3]={m[2][3]}, m[3,4]={m[3][4]}\n"
            f"m[1,3]={m[1][3]}, m[2,4]={m[2][4]}\n"
            f"m[1,4] = {ans}."
        ),
        "trap": "Always evaluate all split points k = 1, 2, 3 — greedy pairing of smallest dimensions can be suboptimal.",
        "takeaway": "MCM DP runs in O(n^3) time and evaluates optimal cost bottom-up by chain length.",
        "is_big_concept": True,
    }


def gen_algo_mst_kruskal(rng: random.Random) -> dict[str, Any]:
    # 5-vertex connected weighted graph A,B,C,D,E with 7 edges
    verts = ["A", "B", "C", "D", "E"]
    edge_pairs = [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("C", "D"), ("C", "E"), ("D", "E")]
    weights = rng.sample(range(1, 25), len(edge_pairs))
    edges = [(u, v, w) for (u, v), w in zip(edge_pairs, weights)]

    # Exact Kruskal MST
    parent = {v: v for v in verts}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    mst_edges = []
    mst_weight = 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            mst_edges.append(f"({u},{v}):{w}")
            mst_weight += w

    edge_desc = ", ".join(f"({u},{v})={w}" for u, v, w in edges)
    return {
        "id": _make_id("algo_mst_kruskal", tuple(weights)),
        "archetype": "algo_mst_kruskal",
        "subject": "Algorithms",
        "topic": "Graph Algorithms",
        "subtopic": "Minimum spanning trees",
        "concept": "Minimum Spanning Tree total weight via Kruskal's greedy algorithm",
        "type": "NAT",
        "marks": 2,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"An undirected weighted graph on vertices {{A, B, C, D, E}} has edges {edge_desc}. What is the TOTAL WEIGHT of its Minimum Spanning Tree?",
        "options": None,
        "answer": str(mst_weight),
        "explanation": (
            f"Sorting edges by weight and adding edges that do not form a cycle (Kruskal's algorithm):\n"
            f"Selected MST edges: {', '.join(mst_edges)}.\n"
            f"Total MST weight = {mst_weight}."
        ),
        "trap": "Skip any edge whose endpoints are already in the same connected component (would create a cycle).",
        "takeaway": "Any MST on |V| vertices has exactly |V| - 1 edges and unique total weight when edge weights are distinct.",
        "is_big_concept": False,
    }


# ==============================================================================
# SECTION 6: THEORY OF COMPUTATION
# ==============================================================================


def gen_toc_dfa_states(rng: random.Random) -> dict[str, Any]:
    variant = rng.choice(["divisible", "product", "suffix"])
    if variant == "divisible":
        m = rng.choice([3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 15])
        return {
            "id": _make_id("toc_dfa_states", (variant, m)),
            "archetype": "toc_dfa_states",
            "subject": "Theory of Computation",
            "topic": "Regular Languages",
            "subtopic": "Finite automata",
            "concept": f"Minimal DFA states for binary divisibility by {m}",
            "type": "NAT",
            "marks": 1,
            "difficulty": "intermediate",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": f"What is the MINIMUM number of states in a DFA over {{0, 1}} that accepts all binary strings whose numerical value is divisible by {m} (treating ε as 0)?",
            "options": None,
            "answer": str(m),
            "explanation": (
                f"Each state tracks the current remainder r ∈ {{0, 1, ..., {m - 1}}} modulo {m} via r' = (2r + b) mod {m}.\n"
                f"All {m} remainders are pairwise Myhill-Nerode distinguishable, so the minimal DFA has {m} states."
            ),
            "trap": "Do not add an extra dead state — every remainder transitions cleanly to another remainder mod m.",
            "takeaway": "Binary divisibility by m (with ε = 0) requires exactly m minimal DFA states.",
            "is_big_concept": False,
        }
    elif variant == "product":
        p = rng.choice([2, 3, 4, 5])
        q_mod = rng.choice([2, 3, 4, 5, 6])
        if p == q_mod:
            q_mod += 1
        ans = p * q_mod
        return {
            "id": _make_id("toc_dfa_states", (variant, p, q_mod)),
            "archetype": "toc_dfa_states",
            "subject": "Theory of Computation",
            "topic": "Regular Languages",
            "subtopic": "Finite automata",
            "concept": "Product DFA state complexity for independent modular symbol counts",
            "type": "NAT",
            "marks": 2,
            "difficulty": "gate",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": (
                f"What is the MINIMUM number of states in a DFA over {{a, b}} accepting all strings w where "
                f"n_a(w) ≡ 0 (mod {p}) AND n_b(w) ≡ 0 (mod {q_mod})?"
            ),
            "options": None,
            "answer": str(ans),
            "explanation": (
                f"Track ordered pairs (n_a mod {p}, n_b mod {q_mod}). There are {p} * {q_mod} = {ans} states, "
                f"all reachable and pairwise distinguishable."
            ),
            "trap": "The counts of 'a' and 'b' vary independently, so states multiply (p * q), not add (p + q).",
            "takeaway": "Intersection of two independent modular-count DFAs requires p * q minimal states.",
            "is_big_concept": False,
        }
    else:
        length = rng.randint(3, 8)
        pattern = "".join(rng.choice(["0", "1"]) for _ in range(length))
        ans = length + 1
        return {
            "id": _make_id("toc_dfa_states", (variant, pattern)),
            "archetype": "toc_dfa_states",
            "subject": "Theory of Computation",
            "topic": "Regular Languages",
            "subtopic": "Regular languages",
            "concept": "Minimal DFA state count for fixed-suffix pattern matching",
            "type": "NAT",
            "marks": 1,
            "difficulty": "foundation",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": f"What is the MINIMUM number of states in a DFA over {{0, 1}} that accepts all strings ENDING with the substring '{pattern}'?",
            "options": None,
            "answer": str(ans),
            "explanation": (
                f"Using KMP prefix-function states representing matched prefix lengths 0, 1, ..., {length} of '{pattern}', "
                f"all {ans} states are reachable and pairwise distinguishable. Minimal DFA states = {ans}."
            ),
            "trap": "Ends-with pattern of length k always requires exactly k + 1 states (regardless of whether pattern repeats symbols).",
            "takeaway": "Minimal DFA for strings ending with a fixed pattern of length k has k + 1 states.",
            "is_big_concept": False,
        }


def gen_toc_decidability_msq(rng: random.Random) -> dict[str, Any]:
    # Curated verified truth-table items for dynamically assembled MSQs
    true_stmts = [
        "Emptiness of a Context-Free Grammar (L(G) = ∅) is decidable.",
        "Membership of a string w in a Context-Free Language is decidable.",
        "Equivalence of two Deterministic Finite Automata (L(D1) = L(D2)) is decidable.",
        "Finiteness of a Regular Language is decidable.",
        "Finiteness of a Context-Free Language is decidable.",
        "Regular languages are closed under complementation and intersection.",
        "Deterministic CFLs (DCFLs) are closed under complementation.",
        "Recursive (decidable) languages are closed under complementation and union.",
        "Recursively enumerable (RE) languages are closed under union and intersection.",
        "Every finite language is regular.",
    ]
    false_stmts = [
        "Equivalence of two Context-Free Grammars (L(G1) = L(G2)) is decidable.",
        "Universality of a Context-Free Grammar (L(G) = Σ*) is decidable.",
        "Ambiguity of an arbitrary Context-Free Grammar is decidable.",
        "Context-Free Languages are closed under intersection and complementation.",
        "Deterministic CFLs (DCFLs) are closed under union and intersection.",
        "Recursively enumerable (RE) languages are closed under complementation.",
        "Emptiness of a Turing Machine language (L(M) = ∅) is decidable.",
        "Checking whether a Turing Machine halts on empty input is decidable.",
        "Intersection of two Context-Free Languages is always context-free.",
        "Every subset of a regular language is regular.",
    ]
    n_true = rng.choice([2, 3])
    picked_t = rng.sample(true_stmts, n_true)
    picked_f = rng.sample(false_stmts, 4 - n_true)
    items = [(s, True) for s in picked_t] + [(s, False) for s in picked_f]
    rng.shuffle(items)
    letters = ["A", "B", "C", "D"]
    opts = {letters[i]: items[i][0] for i in range(4)}
    correct_letters = [letters[i] for i in range(4) if items[i][1]]
    sig = tuple(sorted(opts.values()))
    return {
        "id": _make_id("toc_decidability_msq", sig),
        "archetype": "toc_decidability_msq",
        "subject": "Theory of Computation",
        "topic": "Computability and Undecidability",
        "subtopic": "Undecidability",
        "concept": "Decidability and closure properties across the Chomsky hierarchy",
        "type": "MSQ",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": "Which of the following statements about formal languages and decidability is/are TRUE?",
        "options": opts,
        "answer": ", ".join(correct_letters),
        "msq_answers": correct_letters,
        "explanation": (
            "True statements: " + ", ".join(correct_letters) + ".\n"
            + "\n".join(
                f"- {ltr}: {'TRUE' if items[idx][1] else 'FALSE'} — {items[idx][0]}"
                for idx, ltr in enumerate(letters)
            )
        ),
        "trap": "CFL emptiness/finiteness/membership are decidable, whereas CFL universality/equivalence/ambiguity are UNDECIDABLE.",
        "takeaway": "Memorize the Chomsky hierarchy decidability & closure table — a guaranteed GATE staple.",
        "is_big_concept": True,
    }


# ==============================================================================
# SECTION 7: COMPILER DESIGN
# ==============================================================================


def gen_cd_dag_nodes(rng: random.Random) -> dict[str, Any]:
    # Parameterized DAG problems with verified exact minimal node counts
    templates = [
        ("(a + b) * (a + b) + (a + b)", 5, "Leaves: a, b (2); n1=a+b, n2=n1*n1, n3=n2+n1 (3) => 5 nodes"),
        ("(a + b) * (a + b + c) - (a + b + c)", 7, "Leaves: a,b,c (3); n1=a+b, n2=n1+c, n3=n1*n2, n4=n3-n2 (4) => 7 nodes"),
        ("((a + b) * (c + d)) + ((a + b) - (c + d))", 9, "Leaves: a,b,c,d (4); n1=a+b, n2=c+d, n3=n1*n2, n4=n1-n2, n5=n3+n4 (5) => 9 nodes"),
        ("(x * y) + (x * y) + (x * y)", 5, "Leaves: x, y (2); n1=x*y, n2=n1+n1, n3=n2+n1 (3) => 5 nodes"),
        ("a + b + (a + b) * c + (a + b) * d", 9, "Leaves: a,b,c,d (4); n1=a+b, n2=n1*c, n3=n1+n2, n4=n1*d, n5=n3+n4 (5) => 9 nodes"),
        ("(p - q) * (p - q) + (p - q) * r", 7, "Leaves: p,q,r (3); n1=p-q, n2=n1*n1, n3=n1*r, n4=n2+n3 (4) => 7 nodes"),
        ("((a * b) + c) * ((a * b) + c)", 6, "Leaves: a,b,c (3); n1=a*b, n2=n1+c, n3=n2*n2 (3) => 6 nodes"),
        ("(a + b) * (c - d) + (c - d)", 8, "Leaves: a,b,c,d (4); n1=a+b, n2=c-d, n3=n1*n2, n4=n3+n2 (4) => 8 nodes"),
    ]
    expr, nodes, trace = rng.choice(templates)
    return {
        "id": _make_id("cd_dag_nodes", (expr,)),
        "archetype": "cd_dag_nodes",
        "subject": "Compiler Design",
        "topic": "Runtime and Intermediate Code",
        "subtopic": "Intermediate code generation",
        "concept": "Common subexpression sharing in expression DAGs",
        "type": "NAT",
        "marks": 1,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"What is the MINIMUM number of nodes in the Directed Acyclic Graph (DAG) representing the expression:\n{expr}",
        "options": None,
        "answer": str(nodes),
        "explanation": f"Sharing all identical subexpressions:\n{trace}.",
        "trap": "Do not forget to count the unique leaf variable nodes alongside interior operator nodes.",
        "takeaway": "Expression DAGs merge duplicate leaf and subexpression nodes for local CSE.",
        "is_big_concept": False,
    }


def gen_cd_sethi_ullman(rng: random.Random) -> dict[str, Any]:
    # Exact Ershov / Sethi-Ullman register count for balanced / skewed binary expression trees
    # Tree of height h (complete binary expression tree of 2^h leaves) needs h + 1 registers!
    # Left-linear chain of k operators needs 2 registers!
    variant = rng.choice(["complete", "chain", "asymmetric"])
    if variant == "complete":
        h = rng.choice([2, 3, 4, 5])
        ans = h + 1
        q_text = (
            f"A complete binary expression tree has {2 ** h} distinct leaf variables (height {h}), where every "
            f"internal node is a binary operator requiring both operands in registers. Using the Sethi-Ullman "
            f"(Ershov) algorithm with NO spilling, what is the MINIMUM number of registers required?"
        )
        exp = (
            f"Ershov labels: leaves = 1; when left and right children have equal label r, parent gets r + 1.\n"
            f"For a complete binary tree of height {h}, the root label is {h} + 1 = {ans} registers."
        )
    elif variant == "chain":
        ops = rng.randint(4, 15)
        ans = 2
        q_text = (
            f"Consider the left-associative expression a1 + a2 + ... + a{ops + 1} ({ops} binary '+' operators, "
            f"all operands in memory). If binary '+' requires both operands in registers, what is the MINIMUM "
            f"number of registers required to evaluate it without spilling?"
        )
        exp = "Evaluate left-to-right: hold running accumulator in R1 and load each next operand into R2. Only 2 registers are needed regardless of chain length."
    else:
        hl = rng.choice([2, 3, 4])
        hr = hl - 1
        ans = hl + 1
        q_text = (
            f"In a binary expression tree E = E_L + E_R, the left subtree E_L is a complete binary tree of height {hl} "
            f"(needing {hl + 1} registers) and the right subtree E_R is a complete binary tree of height {hr} "
            f"(needing {hr + 1} registers). What is the MINIMUM number of registers required to evaluate E without spilling?"
        )
        exp = (
            f"By Sethi-Ullman: evaluate the heavier subtree E_L first (using {hl + 1} regs), keep its result in 1 reg, "
            f"then evaluate E_R using {hr + 1} regs. Total needed = max({hl + 1}, {hr + 1} + 1) = max({hl + 1}, {hl + 1}) = {ans}."
        )
    return {
        "id": _make_id("cd_sethi_ullman", (variant, ans, rng.randint(1, 3) if variant == "chain" else 0)),
        "archetype": "cd_sethi_ullman",
        "subject": "Compiler Design",
        "topic": "Code Optimization and Data Flow",
        "subtopic": "Liveness analysis",
        "concept": "Minimum register allocation via Sethi-Ullman / Ershov numbering",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": q_text,
        "options": None,
        "answer": str(ans),
        "explanation": exp,
        "trap": "Always evaluate the subtree with the LARGER Ershov label first so max(L, R) applies when L != R.",
        "takeaway": "Sethi-Ullman rule: parent(L, R) = L + 1 if L == R else max(L, R).",
        "is_big_concept": False,
    }


# ==============================================================================
# SECTION 8: OPERATING SYSTEMS
# ==============================================================================


def gen_os_cpu_rr(rng: random.Random) -> dict[str, Any]:
    q_quantum = rng.choice([2, 3, 4])
    arrivals = [0, rng.randint(1, 2), rng.randint(2, 4), rng.randint(3, 5)]
    arrivals.sort()
    bursts = [rng.randint(3, 9) for _ in range(4)]

    # Exact Round Robin simulation
    n = 4
    rem = list(bursts)
    ct = [0] * n
    time = 0
    ready: deque[int] = deque()
    in_q = [False] * n

    def enqueue_arrivals(t_now: int) -> None:
        for idx in range(n):
            if not in_q[idx] and arrivals[idx] <= t_now and rem[idx] > 0:
                ready.append(idx)
                in_q[idx] = True

    enqueue_arrivals(0)
    done = 0
    while done < n:
        if not ready:
            time = min(arrivals[i] for i in range(n) if rem[i] > 0 and not in_q[i])
            enqueue_arrivals(time)
        p = ready.popleft()
        run = min(q_quantum, rem[p])
        time += run
        rem[p] -= run
        enqueue_arrivals(time)
        if rem[p] == 0:
            ct[p] = time
            done += 1
        else:
            ready.append(p)

    wt = [ct[i] - arrivals[i] - bursts[i] for i in range(n)]
    avg_wt = round(sum(wt) / n, 2)
    rows = ", ".join(f"P{i+1}(AT={arrivals[i]}, BT={bursts[i]})" for i in range(n))
    return {
        "id": _make_id("os_cpu_rr", (q_quantum, tuple(arrivals), tuple(bursts))),
        "archetype": "os_cpu_rr",
        "subject": "Operating Systems",
        "topic": "Processes and Scheduling",
        "subtopic": "CPU scheduling",
        "concept": "Round Robin scheduling Gantt simulation and average waiting time",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"Four processes arrive with (Arrival Time, CPU Burst) in ms: {rows}. "
            f"Using Round Robin scheduling with Time Quantum = {q_quantum} ms (zero context-switch overhead; "
            f"newly arriving processes enter the ready queue before a preempted process re-enters), "
            f"what is the AVERAGE WAITING TIME (in ms, rounded to 2 decimal places)?"
        ),
        "options": None,
        "answer": f"{avg_wt:g}",
        "explanation": (
            f"Exact RR simulation yields Completion Times CT = {ct}.\n"
            f"Waiting Times WT = CT - AT - BT = {wt}.\n"
            f"Average Waiting Time = ({' + '.join(map(str, wt))}) / 4 = {avg_wt:g} ms."
        ),
        "trap": "Enqueue any process arriving during or at the end of a quantum BEFORE re-queueing the preempted process.",
        "takeaway": "Always compute CT from the Gantt chart, then TAT = CT - AT and WT = TAT - BT.",
        "is_big_concept": False,
    }


def gen_os_page_replacement(rng: random.Random) -> dict[str, Any]:
    algo = rng.choice(["FIFO", "LRU", "OPTIMAL"])
    frames_n = rng.choice([3, 4])
    ref_len = rng.choice([12, 14, 15])
    refs = [rng.randint(1, 6) for _ in range(ref_len)]

    faults = 0
    if algo == "FIFO":
        q: deque[int] = deque()
        for r in refs:
            if r not in q:
                faults += 1
                if len(q) == frames_n:
                    q.popleft()
                q.append(r)
    elif algo == "LRU":
        cache: list[int] = []
        for r in refs:
            if r in cache:
                cache.remove(r)
                cache.append(r)
            else:
                faults += 1
                if len(cache) == frames_n:
                    cache.pop(0)
                cache.append(r)
    else:  # OPTIMAL
        mem: list[int] = []
        for idx, r in enumerate(refs):
            if r not in mem:
                faults += 1
                if len(mem) < frames_n:
                    mem.append(r)
                else:
                    # Evict page used farthest in future (or never)
                    farthest_pos = -1
                    evict_page = mem[0]
                    for page in mem:
                        try:
                            pos = refs.index(page, idx + 1)
                        except ValueError:
                            evict_page = page
                            break
                        if pos > farthest_pos:
                            farthest_pos = pos
                            evict_page = page
                    mem[mem.index(evict_page)] = r

    return {
        "id": _make_id("os_page_replacement", (algo, frames_n, tuple(refs))),
        "archetype": "os_page_replacement",
        "subject": "Operating Systems",
        "topic": "Memory and Storage",
        "subtopic": "Virtual memory",
        "concept": f"{algo} page replacement fault counting",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A system has {frames_n} initially empty page frames and processes the reference string:\n"
            f"{', '.join(map(str, refs))}\n"
            f"How many PAGE FAULTS occur under the {algo} page replacement policy?"
        ),
        "options": None,
        "answer": str(faults),
        "explanation": (
            f"Simulating {frames_n}-frame {algo} across the {ref_len} references gives {faults} page faults "
            f"and {ref_len - faults} page hits."
        ),
        "trap": (
            "FIFO suffers from Belady's anomaly; LRU and Optimal are stack algorithms and never suffer from Belady's anomaly."
        ),
        "takeaway": "Trace frame contents step by step: LRU evicts oldest LAST-USED page; Optimal evicts farthest NEXT-USED page.",
        "is_big_concept": True,
    }


def gen_os_tlb_emat(rng: random.Random) -> dict[str, Any]:
    levels = rng.choice([1, 2, 3])
    t_tlb = rng.choice([10, 15, 20, 25])
    t_mem = rng.choice([80, 100, 120, 150])
    hit_pct = rng.choice([80, 85, 90, 95, 98])
    h = hit_pct / 100.0
    hit_time = t_tlb + t_mem
    miss_time = t_tlb + (levels + 1) * t_mem
    emat = round(h * hit_time + (1.0 - h) * miss_time, 2)
    return {
        "id": _make_id("os_tlb_emat", (levels, t_tlb, t_mem, hit_pct)),
        "archetype": "os_tlb_emat",
        "subject": "Operating Systems",
        "topic": "Memory and Storage",
        "subtopic": "Memory management",
        "concept": f"Effective Memory Access Time (EMAT) for {levels}-level paging with TLB",
        "type": "NAT",
        "marks": 2,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"In a {levels}-level paging system, main memory access time is {t_mem} ns, TLB access time is {t_tlb} ns, "
            f"and TLB hit ratio is {hit_pct}%. On a TLB miss, all {levels} page table level(s) and the data page "
            f"are fetched from main memory (no page faults). What is the EMAT in ns (rounded to 2 decimal places)?"
        ),
        "options": None,
        "answer": f"{emat:g}",
        "explanation": (
            f"- TLB Hit time = {t_tlb} + {t_mem} = {hit_time} ns.\n"
            f"- TLB Miss time = {t_tlb} + ({levels} + 1)*{t_mem} = {miss_time} ns.\n"
            f"- EMAT = {h:.2f}*{hit_time} + {1 - h:.2f}*{miss_time} = {emat:g} ns."
        ),
        "trap": f"A TLB miss in a {levels}-level page table requires {levels} + 1 = {levels + 1} main memory accesses (page tables + actual data).",
        "takeaway": "EMAT (k-level paging) = H*(T_tlb + T_mem) + (1-H)*(T_tlb + (k+1)*T_mem).",
        "is_big_concept": False,
    }


def gen_os_disk_scheduling(rng: random.Random) -> dict[str, Any]:
    algo = rng.choice(["SCAN", "C-SCAN", "SSTF"])
    max_cyl = 199
    head = rng.randint(30, 150)
    reqs = rng.sample([c for c in range(5, 195) if c != head], 7)
    if algo == "SCAN":
        # Moving towards 199 then reversing to min(reqs)
        low = min(reqs)
        move = (max_cyl - head) + (max_cyl - low) if low < head else (max(reqs) - head)
        exp = f"SCAN moves {head} -> {max_cyl} ({max_cyl - head}), then down to {low} ({max_cyl - low}). Total = {move}."
        dir_txt = "moving towards cylinder 199"
    elif algo == "C-SCAN":
        below = [r for r in reqs if r < head]
        if below:
            highest_below = max(below)
            move = (max_cyl - head) + max_cyl + highest_below
            exp = f"C-SCAN moves {head} -> {max_cyl} ({max_cyl - head}), jumps {max_cyl} -> 0 ({max_cyl}), then 0 -> {highest_below} ({highest_below}). Total = {move}."
        else:
            move = max(reqs) - head
            exp = f"All requests are >= {head}: total movement = {max(reqs)} - {head} = {move}."
        dir_txt = "moving towards cylinder 199 (counting return jump 199->0)"
    else:  # SSTF
        cur = head
        rem = list(reqs)
        move = 0
        order = []
        while rem:
            nxt = min(rem, key=lambda x: (abs(x - cur), x))
            move += abs(nxt - cur)
            cur = nxt
            order.append(nxt)
            rem.remove(nxt)
        exp = f"SSTF service order from {head}: {order}. Total head movement = {move}."
        dir_txt = "initially at cylinder " + str(head)

    return {
        "id": _make_id("os_disk_scheduling", (algo, head, tuple(reqs))),
        "archetype": "os_disk_scheduling",
        "subject": "Operating Systems",
        "topic": "Processes and Scheduling",
        "subtopic": "I/O scheduling",
        "concept": f"{algo} disk scheduling total head movement calculation",
        "type": "NAT",
        "marks": 2,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A disk has cylinders 0 to {max_cyl}. Pending cylinder requests are: {', '.join(map(str, reqs))}. "
            f"The disk head is at cylinder {head} ({dir_txt}). "
            f"Using {algo} disk scheduling, what is the TOTAL head movement (in cylinders)?"
        ),
        "options": None,
        "answer": str(move),
        "explanation": exp,
        "trap": "SCAN touches the extreme boundary cylinder (199) before reversing, unlike LOOK which stops at the last request.",
        "takeaway": "Always check whether the policy is SCAN/C-SCAN (touches boundary) vs LOOK/C-LOOK (reverses at last request).",
        "is_big_concept": False,
    }


def gen_os_deadlock_min_res(rng: random.Random) -> dict[str, Any]:
    n_proc = rng.randint(3, 8)
    max_need = [rng.randint(2, 6) for _ in range(n_proc)]
    # Minimum resources to guarantee deadlock-freedom = sum(max_need[i] - 1) + 1
    ans = sum(m - 1 for m in max_need) + 1
    return {
        "id": _make_id("os_deadlock_min_res", tuple(max_need)),
        "archetype": "os_deadlock_min_res",
        "subject": "Operating Systems",
        "topic": "Synchronization and Deadlocks",
        "subtopic": "Deadlocks",
        "concept": "Pigeonhole bound for guaranteed deadlock-free resource allocation",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A system has {n_proc} processes sharing identical instances of a single resource type. "
            f"Their maximum resource requirements are {max_need}. What is the MINIMUM number of resource "
            f"instances required to GUARANTEE that the system can NEVER deadlock?"
        ),
        "options": None,
        "answer": str(ans),
        "explanation": (
            f"Worst-case deadlock allocation gives each process (Max_i - 1) instances: "
            f"sum = {' + '.join(str(m - 1) for m in max_need)} = {ans - 1}.\n"
            f"Adding 1 extra instance guarantees at least one process finishes and releases all its resources.\n"
            f"Minimum instances = {ans - 1} + 1 = {ans}."
        ),
        "trap": "Do not forget the '+ 1' after summing (Max_i - 1); sum(Max_i - 1) is the MAXIMUM that CAN still deadlock.",
        "takeaway": "Deadlock-free minimum resources R_min = sum(Max_i - 1) + 1.",
        "is_big_concept": False,
    }


# ==============================================================================
# SECTION 9: DATABASES
# ==============================================================================


def gen_db_btree_order(rng: random.Random) -> dict[str, Any]:
    blk = rng.choice([512, 1024, 2048, 4096])
    key_s = rng.choice([8, 10, 12, 16, 20])
    bptr = rng.choice([4, 6, 8])
    rptr = rng.choice([6, 8, 10])
    node_type = rng.choice(["INTERNAL", "LEAF"])
    if node_type == "INTERNAL":
        # p * bptr + (p - 1) * key_s <= blk => p <= (blk + key_s) // (bptr + key_s)
        order = (blk + key_s) // (bptr + key_s)
        exp = (
            f"Internal B+ tree node of order p stores p block pointers and (p - 1) keys:\n"
            f"p*{bptr} + (p - 1)*{key_s} <= {blk} => {bptr + key_s}*p <= {blk + key_s} => p_max = {order}."
        )
        q_text = (
            f"A B+ tree index uses block size = {blk} bytes, search key size = {key_s} bytes, and "
            f"block pointer size = {bptr} bytes. What is the MAXIMUM order p (max block pointers) of an INTERNAL node?"
        )
    else:
        # Leaf node: p_leaf * (key_s + rptr) + bptr <= blk
        order = (blk - bptr) // (key_s + rptr)
        exp = (
            f"Leaf B+ tree node stores p_leaf (key, record-pointer) pairs plus 1 sibling block pointer:\n"
            f"p_leaf*({key_s} + {rptr}) + {bptr} <= {blk} => p_leaf <= {blk - bptr} / {key_s + rptr} => p_leaf = {order}."
        )
        q_text = (
            f"A B+ tree index uses block size = {blk} bytes, search key size = {key_s} bytes, "
            f"record pointer size = {rptr} bytes, and block pointer size = {bptr} bytes. "
            f"What is the MAXIMUM number of (key, record-pointer) entries in a LEAF node?"
        )
    return {
        "id": _make_id("db_btree_order", (node_type, blk, key_s, bptr, rptr)),
        "archetype": "db_btree_order",
        "subject": "Databases",
        "topic": "Storage and Indexing",
        "subtopic": "B+ trees",
        "concept": f"B+ tree {node_type.lower()} node maximum order calculation",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": q_text,
        "options": None,
        "answer": str(order),
        "explanation": exp,
        "trap": "Internal B+ nodes have NO record pointers; leaf B+ nodes include record pointers PLUS one next-leaf block pointer.",
        "takeaway": "Internal: p*P_b + (p-1)*K <= B; Leaf: p_leaf*(K + P_r) + P_b <= B.",
        "is_big_concept": True,
    }


def gen_db_candidate_keys(rng: random.Random) -> dict[str, Any]:
    # Exact attribute-closure solver on diverse 5-attribute FD templates!
    attrs = {"A", "B", "C", "D", "E"}
    fd_bank = [
        ([("A", "BC"), ("B", "D"), ("D", "E"), ("E", "A")], "A->BC, B->D, D->E, E->A"),
        ([("AB", "C"), ("C", "D"), ("D", "E"), ("E", "A")], "AB->C, C->D, D->E, E->A"),
        ([("A", "B"), ("BC", "D"), ("D", "E"), ("E", "A")], "A->B, BC->D, D->E, E->A"),
        ([("AB", "CD"), ("C", "E"), ("E", "A"), ("D", "B")], "AB->CD, C->E, E->A, D->B"),
        ([("A", "BC"), ("CD", "E"), ("E", "A"), ("B", "D")], "A->BC, CD->E, E->A, B->D"),
        ([("AC", "BD"), ("B", "E"), ("E", "C"), ("D", "A")], "AC->BD, B->E, E->C, D->A"),
        ([("AB", "C"), ("BC", "D"), ("CD", "E"), ("DE", "A"), ("EA", "B")], "AB->C, BC->D, CD->E, DE->A, EA->B"),
        ([("A", "D"), ("BC", "AE"), ("D", "B"), ("E", "C")], "A->D, BC->AE, D->B, E->C"),
    ]
    fds, _ = rng.choice(fd_bank)
    # Apply random permutation of attribute names A..E so every instance is structurally fresh!
    perm = list("ABCDE")
    rng.shuffle(perm)
    mp = dict(zip("ABCDE", perm))
    mapped_fds = [
        ("".join(sorted(mp[ch] for ch in lhs)), "".join(sorted(mp[ch] for ch in rhs)))
        for lhs, rhs in fds
    ]

    def closure(seed_set: frozenset[str]) -> frozenset[str]:
        cur = set(seed_set)
        changed = True
        while changed:
            changed = False
            for lhs, rhs in mapped_fds:
                if set(lhs).issubset(cur) and not set(rhs).issubset(cur):
                    cur.update(rhs)
                    changed = True
        return frozenset(cur)

    # Enumerate all minimal superkeys (candidate keys)
    from itertools import combinations
    ckeys: list[frozenset[str]] = []
    sorted_attrs = sorted(attrs)
    for r_sz in range(1, len(sorted_attrs) + 1):
        for comb in combinations(sorted_attrs, r_sz):
            s = frozenset(comb)
            if any(k.issubset(s) for k in ckeys):
                continue
            if closure(s) == attrs:
                ckeys.append(s)

    fd_str = ", ".join(f"{l} -> {r}" for l, r in mapped_fds)
    ck_list = ", ".join("".join(sorted(k)) for k in ckeys)
    return {
        "id": _make_id("db_candidate_keys", (fd_str,)),
        "archetype": "db_candidate_keys",
        "subject": "Databases",
        "topic": "Database Design",
        "subtopic": "Normal forms",
        "concept": "Finding all candidate keys via attribute closure",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"Consider relation R(A, B, C, D, E) with functional dependencies:\nF = {{ {fd_str} }}\nHow many CANDIDATE KEYS does R have?",
        "options": None,
        "answer": str(len(ckeys)),
        "explanation": (
            f"Computing attribute closures X+ = {{A, B, C, D, E}} and keeping only minimal superkeys:\n"
            f"Candidate keys = {{ {ck_list} }}.\nTotal candidate keys = {len(ckeys)}."
        ),
        "trap": "Always verify minimality — a proper superset of a candidate key is a superkey, NOT a candidate key.",
        "takeaway": "Attributes missing from every RHS must appear in every candidate key.",
        "is_big_concept": False,
    }


def gen_db_serializability(rng: random.Random) -> dict[str, Any]:
    # Generate a 3-transaction schedule and compute exact conflict precedence graph!
    items = ["X", "Y", "Z"]
    ops: list[tuple[str, int, str]] = []
    for _ in range(7):
        op_type = rng.choice(["R", "W"])
        tid = rng.choice([1, 2, 3])
        item = rng.choice(items)
        ops.append((op_type, tid, item))

    # Build precedence graph
    adj: dict[int, set[int]] = {1: set(), 2: set(), 3: set()}
    for i in range(len(ops)):
        o1, t1, x1 = ops[i]
        for j in range(i + 1, len(ops)):
            o2, t2, x2 = ops[j]
            if t1 != t2 and x1 == x2 and ("W" in (o1, o2)):
                adj[t1].add(t2)

    # Cycle detection (3-node DFS)
    has_cycle = False
    for start in (1, 2, 3):
        visited: set[int] = set()
        stack = list(adj[start])
        while stack:
            cur = stack.pop()
            if cur == start:
                has_cycle = True
                break
            if cur not in visited:
                visited.add(cur)
                stack.extend(adj[cur])
        if has_cycle:
            break

    sched_str = " ; ".join(f"{o}{t}({x})" for o, t, x in ops)
    edges_str = ", ".join(f"T{u}->T{v}" for u in (1, 2, 3) for v in sorted(adj[u])) or "none"
    if has_cycle:
        correct = "Not conflict serializable (precedence graph contains a cycle)"
        dists = [
            "Conflict serializable with unique equivalent serial order T1 -> T2 -> T3",
            "Conflict serializable because every transaction reads before writing",
            "Conflict serializable because precedence graph is acyclic",
        ]
    else:
        correct = "Conflict serializable (precedence graph is acyclic)"
        dists = [
            "Not conflict serializable because T1 and T2 access the same data item",
            "Not conflict serializable due to a cycle in the precedence graph",
            "Not conflict serializable because write-write conflicts exist",
        ]
    opts, ans = _build_mcq(rng, correct, dists)
    return {
        "id": _make_id("db_serializability", (sched_str,)),
        "archetype": "db_serializability",
        "subject": "Databases",
        "topic": "Transactions",
        "subtopic": "Concurrency control",
        "concept": "Conflict serializability via precedence graph cycle detection",
        "type": "MCQ",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"Consider the concurrent schedule S of transactions T1, T2, T3:\nS: {sched_str}\nWhich statement about S is TRUE?",
        "options": opts,
        "answer": ans,
        "explanation": (
            f"Draw directed edge Ti -> Tj whenever Ti executes before Tj on the same data item and at least one is Write.\n"
            f"Precedence edges: {edges_str}.\n"
            f"Cycle present: {'YES => NOT conflict serializable' if has_cycle else 'NO => Conflict serializable'}."
        ),
        "trap": "Two reads R_i(X) and R_j(X) do NOT conflict and never add an edge.",
        "takeaway": "A schedule is conflict serializable iff its conflict precedence graph is a DAG (acyclic).",
        "is_big_concept": True,
    }


# ==============================================================================
# SECTION 10: COMPUTER NETWORKS
# ==============================================================================


def gen_cn_subnet_cidr(rng: random.Random) -> dict[str, Any]:
    base_prefix = rng.choice([16, 20, 22, 24])
    borrow = rng.choice([2, 3, 4, 5])
    new_prefix = base_prefix + borrow
    if new_prefix > 30:
        new_prefix = 28
        borrow = new_prefix - base_prefix
    n_subnets = 2 ** borrow
    usable_hosts = (2 ** (32 - new_prefix)) - 2
    oct1 = rng.choice([192, 172, 200, 198, 10])
    oct2 = rng.randint(10, 220)
    return {
        "id": _make_id("cn_subnet_cidr", (oct1, oct2, base_prefix, borrow)),
        "archetype": "cn_subnet_cidr",
        "subject": "Computer Networks",
        "topic": "Network Layer and Routing",
        "subtopic": "CIDR notation",
        "concept": "Equal-size CIDR subnetting and usable host capacity",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"An organization holds the CIDR block {oct1}.{oct2}.0.0/{base_prefix} and divides it into "
            f"{n_subnets} equal-sized subnets. What is the MAXIMUM number of USABLE host IPv4 addresses in EACH subnet?"
        ),
        "options": None,
        "answer": str(usable_hosts),
        "explanation": (
            f"1. {n_subnets} = 2^{borrow} subnets => borrow {borrow} host bits => new prefix /{new_prefix}.\n"
            f"2. Remaining host bits = 32 - {new_prefix} = {32 - new_prefix}.\n"
            f"3. Usable host addresses = 2^{32 - new_prefix} - 2 = {usable_hosts}."
        ),
        "trap": "Always subtract 2 (network ID and directed broadcast address) for usable hosts.",
        "takeaway": "Usable hosts per /p IPv4 subnet = 2^(32 - p) - 2.",
        "is_big_concept": False,
    }


def gen_cn_ipv4_frag(rng: random.Random) -> dict[str, Any]:
    hdr = 20
    mtu = rng.choice([500, 620, 1000, 1200, 1500])
    max_payload = ((mtu - hdr) // 8) * 8
    n_frags = rng.choice([3, 4, 5])
    last_extra = rng.choice([100, 240, 320, 400])
    if last_extra >= max_payload:
        last_extra = max_payload // 2
    total_payload = (n_frags - 1) * max_payload + last_extra
    total_len = hdr + total_payload
    last_offset = ((n_frags - 1) * max_payload) // 8
    return {
        "id": _make_id("cn_ipv4_frag", (total_len, mtu)),
        "archetype": "cn_ipv4_frag",
        "subject": "Computer Networks",
        "topic": "Network Layer and Routing",
        "subtopic": "IP fragmentation",
        "concept": "IPv4 MTU fragmentation and 8-byte scaled fragment offset",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"An IPv4 datagram of total length {total_len} bytes (20-byte header + {total_payload}-byte payload) "
            f"arrives at a router whose outgoing link has MTU = {mtu} bytes. What is the FRAGMENT OFFSET "
            f"field value of the LAST (fragment #{n_frags}) fragment?"
        ),
        "options": None,
        "answer": str(last_offset),
        "explanation": (
            f"1. Max payload per non-final fragment must be a multiple of 8 <= (MTU - 20) = {mtu - 20} => {max_payload} bytes.\n"
            f"2. First {n_frags - 1} fragments carry {n_frags - 1} * {max_payload} = {(n_frags - 1) * max_payload} payload bytes.\n"
            f"3. Last fragment starts at byte {(n_frags - 1) * max_payload} => Fragment Offset = {(n_frags - 1) * max_payload} / 8 = {last_offset}."
        ),
        "trap": "Non-final fragment payloads MUST be rounded DOWN to a multiple of 8 bytes, and offset is in 8-byte units.",
        "takeaway": "Max fragment data = floor((MTU - H)/8) * 8; Offset = starting_payload_byte / 8.",
        "is_big_concept": False,
    }


def gen_cn_csmacd(rng: random.Random) -> dict[str, Any]:
    bw_mbps = rng.choice([10, 20, 50, 100, 200, 1000])
    dist_m = rng.choice([500, 1000, 1500, 2000, 2500])
    speed = 2 * (10 ** 8)  # 2 * 10^8 m/s
    # L_min (bits) = bw * 2 * (dist / speed)
    l_bits = (bw_mbps * (10 ** 6) * 2 * dist_m) // speed
    l_bytes = l_bits // 8
    return {
        "id": _make_id("cn_csmacd", (bw_mbps, dist_m)),
        "archetype": "cn_csmacd",
        "subject": "Computer Networks",
        "topic": "Data Link Layer",
        "subtopic": "Ethernet",
        "concept": "CSMA/CD collision detection condition T_t >= 2 * T_p",
        "type": "NAT",
        "marks": 1,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A {dist_m}-meter CSMA/CD LAN operates at {bw_mbps} Mbps with signal propagation speed 2 * 10^8 m/s. "
            f"What is the MINIMUM frame size (in BYTES) required for reliable collision detection?"
        ),
        "options": None,
        "answer": str(l_bytes),
        "explanation": (
            f"1. T_p = {dist_m} / (2 * 10^8) = {dist_m / 200.0:g} us.\n"
            f"2. CSMA/CD requires T_t >= 2 * T_p => L_min = {bw_mbps} Mbps * 2 * T_p = {l_bits} bits = {l_bytes} bytes."
        ),
        "trap": "Check whether the question asks for BITS or BYTES (divide bits by 8 for bytes).",
        "takeaway": "CSMA/CD: L_min / B >= 2 * d / v.",
        "is_big_concept": False,
    }


def gen_cn_tcp_cwnd(rng: random.Random) -> dict[str, Any]:
    mss = rng.choice([1, 2, 4])
    ssthresh = mss * rng.choice([8, 16, 32])
    rtts = rng.randint(5, 9)
    cwnd = mss
    trace = [f"Start: {cwnd} KB"]
    for r in range(1, rtts + 1):
        if cwnd < ssthresh:
            cwnd = min(cwnd * 2, ssthresh)
            phase = "Slow Start"
        else:
            cwnd += mss
            phase = "Congestion Avoidance"
        trace.append(f"RTT {r} ({phase}): {cwnd} KB")
    return {
        "id": _make_id("cn_tcp_cwnd", (mss, ssthresh, rtts)),
        "archetype": "cn_tcp_cwnd",
        "subject": "Computer Networks",
        "topic": "Transport and Application Layers",
        "subtopic": "TCP congestion control",
        "concept": "TCP Reno Slow Start to Congestion Avoidance cwnd evolution",
        "type": "NAT",
        "marks": 2,
        "difficulty": "gate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"In a TCP Reno connection, MSS = {mss} KB, initial ssthresh = {ssthresh} KB, and cwnd starts at "
            f"{mss} KB (1 MSS). Assuming no packet loss and no receiver-window bottleneck, what is cwnd (in KB) "
            f"at the END of RTT #{rtts}?"
        ),
        "options": None,
        "answer": str(cwnd),
        "explanation": "\n".join(trace) + f"\nFinal cwnd = {cwnd} KB.",
        "trap": "Switch from exponential doubling (Slow Start) to linear +1 MSS/RTT immediately upon reaching ssthresh.",
        "takeaway": "Slow Start doubles cwnd per RTT until ssthresh; Congestion Avoidance adds 1 MSS per RTT.",
        "is_big_concept": True,
    }


def gen_cn_sliding_window(rng: random.Random) -> dict[str, Any]:
    bw_mbps = rng.choice([1, 2, 4, 8, 10])
    frame_bytes = rng.choice([500, 1000, 1250, 2000])
    tp_ms = rng.choice([5, 10, 20, 25])
    # Tt in ms = (frame_bytes * 8) / (bw_mbps * 1000)
    tt_ms = (frame_bytes * 8.0) / (bw_mbps * 1000.0)
    a = tp_ms / tt_ms
    # Min window size for 100% link utilization = ceil(1 + 2a)
    min_w = math.ceil(1.0 + 2.0 * a)
    ask = rng.choice(["min_window", "seq_bits_sr"])
    if ask == "min_window":
        return {
            "id": _make_id("cn_sliding_window", (ask, bw_mbps, frame_bytes, tp_ms)),
            "archetype": "cn_sliding_window",
            "subject": "Computer Networks",
            "topic": "Layering and Switching",
            "subtopic": "Network performance metrics",
            "concept": "Optimal sliding-window size for 100% link utilization",
            "type": "NAT",
            "marks": 2,
            "difficulty": "gate",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": (
                f"A {bw_mbps} Mbps link has one-way propagation delay {tp_ms} ms and sends {frame_bytes}-byte frames. "
                f"Neglecting ACK transmission time, what is the MINIMUM sender window size (in frames) required to "
                f"achieve 100% link utilization?"
            ),
            "options": None,
            "answer": str(min_w),
            "explanation": (
                f"1. T_t = ({frame_bytes} * 8 bits) / ({bw_mbps} * 10^6 bps) = {tt_ms:g} ms.\n"
                f"2. a = T_p / T_t = {tp_ms} / {tt_ms:g} = {a:g}.\n"
                f"3. For 100% utilization, W >= 1 + 2a = {1 + 2 * a:g} => W_min = {min_w}."
            ),
            "trap": "Always take the CEILING of (1 + 2a) since window size must be an integer number of frames.",
            "takeaway": "100% utilization requires sender window W >= ceil(1 + 2 * T_p / T_t).",
            "is_big_concept": False,
        }
    else:
        seq_bits = math.ceil(math.log2(2 * min_w))
        return {
            "id": _make_id("cn_sliding_window", (ask, bw_mbps, frame_bytes, tp_ms)),
            "archetype": "cn_sliding_window",
            "subject": "Computer Networks",
            "topic": "Transport and Application Layers",
            "subtopic": "TCP flow control",
            "concept": "Sequence number bit-width for Selective Repeat ARQ at full utilization",
            "type": "NAT",
            "marks": 2,
            "difficulty": "gate",
            "source": "GATE-STYLE PRACTICE QUESTION",
            "q": (
                f"A {bw_mbps} Mbps link with {tp_ms} ms one-way propagation delay sends {frame_bytes}-byte frames "
                f"using Selective Repeat ARQ. What is the MINIMUM number of bits required in the sequence number "
                f"field to support 100% link utilization?"
            ),
            "options": None,
            "answer": str(seq_bits),
            "explanation": (
                f"1. T_t = {tt_ms:g} ms, a = {a:g} => optimal sender window W_s = ceil(1 + 2a) = {min_w}.\n"
                f"2. Selective Repeat requires sequence space >= 2 * W_s = {2 * min_w}.\n"
                f"3. Minimum bits = ceil(log2({2 * min_w})) = {seq_bits} bits."
            ),
            "trap": "Selective Repeat needs 2*W_s sequence numbers (unlike Go-Back-N which needs W_s + 1).",
            "takeaway": "Selective Repeat sequence bits = ceil(log2(2 * W_s)).",
            "is_big_concept": False,
        }


# ==============================================================================
# SEPARATE SUBJECT: GENERAL APTITUDE (ALL 4 AREAS!)
# ==============================================================================


def gen_ga_quant_percent(rng: random.Random) -> dict[str, Any]:
    a = rng.choice([10, 15, 20, 25, 30, 40, 50])
    b = rng.choice([-40, -30, -25, -20, -15, -10, 10, 20, 25, 30])
    net = round(a + b + (a * b) / 100.0, 2)
    b_verb = f"increased by {b}%" if b > 0 else f"decreased by {abs(b)}%"
    return {
        "id": _make_id("ga_quant_percent", (a, b)),
        "archetype": "ga_quant_percent",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Quantitative Aptitude",
        "subtopic": "Percentages",
        "concept": "Net successive percentage change calculation",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"The value of an asset is first increased by {a}% and then {b_verb}. What is the NET percentage change (use negative sign for decrease)?",
        "options": None,
        "answer": f"{net:g}",
        "explanation": f"Net % change = a + b + (a*b)/100 = {a} + ({b}) + ({a}*{b})/100 = {net:g}%.",
        "trap": "The second percentage applies to the NEW value, not the original value.",
        "takeaway": "Successive changes a% and b% combine to (a + b + ab/100)%.",
        "is_big_concept": False,
    }


def gen_ga_quant_log(rng: random.Random) -> dict[str, Any]:
    # log_2(x) + log_4(x) + log_8(x) = rhs => (1 + 1/2 + 1/3) log_2(x) = (11/6) log_2(x)
    k = rng.randint(1, 5)  # log_2(x) = 6*k or 2*k
    variant = rng.choice(["2_4_16", "3_9_27"])
    if variant == "2_4_16":
        # (7/4) log2(x) = 7*k/4 => log2(x) = k => x = 2^k
        exp_val = rng.randint(2, 6)
        num = 7 * exp_val
        ans = 2 ** exp_val
        q_text = f"If log_2(x) + log_4(x) + log_16(x) = {num}/4, what is the value of x?"
        exp = f"(1 + 1/2 + 1/4) log_2(x) = (7/4) log_2(x) = {num}/4 => log_2(x) = {exp_val} => x = 2^{exp_val} = {ans}."
    else:
        # (1 + 1/2 + 1/3) log3(x) = (11/6) log3(x) = 11*exp_val/6 => x = 3^exp_val
        exp_val = rng.randint(2, 4)
        num = 11 * exp_val
        ans = 3 ** exp_val
        q_text = f"If log_3(x) + log_9(x) + log_27(x) = {num}/6, what is the value of x?"
        exp = f"(1 + 1/2 + 1/3) log_3(x) = (11/6) log_3(x) = {num}/6 => log_3(x) = {exp_val} => x = 3^{exp_val} = {ans}."
    return {
        "id": _make_id("ga_quant_log", (variant, exp_val)),
        "archetype": "ga_quant_log",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Quantitative Aptitude",
        "subtopic": "Logarithms",
        "concept": "Solving logarithmic equations using change-of-base identity",
        "type": "NAT",
        "marks": 1,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": q_text,
        "options": None,
        "answer": str(ans),
        "explanation": exp,
        "trap": "Use log_(b^m)(x) = (1/m) * log_b(x).",
        "takeaway": "Convert all logarithms to their smallest common prime base.",
        "is_big_concept": False,
    }


def gen_ga_quant_pnc(rng: random.Random) -> dict[str, Any]:
    boys = rng.randint(3, 6)
    girls = rng.randint(2, min(boys, 4))
    ans = math.factorial(boys) * math.perm(boys + 1, girls)
    return {
        "id": _make_id("ga_quant_pnc", (boys, girls)),
        "archetype": "ga_quant_pnc",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Quantitative Aptitude",
        "subtopic": "Permutations",
        "concept": "Gap method for non-adjacent linear seating arrangements",
        "type": "NAT",
        "marks": 2,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"In how many ways can {boys} boys and {girls} girls sit in a row such that NO TWO girls sit next to each other?",
        "options": None,
        "answer": str(ans),
        "explanation": (
            f"1. Arrange {boys} boys in {boys}! = {math.factorial(boys)} ways, creating {boys + 1} gaps.\n"
            f"2. Place {girls} girls into {boys + 1} gaps in P({boys + 1}, {girls}) = {math.perm(boys + 1, girls)} ways.\n"
            f"Total = {math.factorial(boys)} * {math.perm(boys + 1, girls)} = {ans}."
        ),
        "trap": "Do not subtract 'all girls together' from total — that still allows 2 girls to sit adjacent when girls >= 3.",
        "takeaway": "Always use the Gap Method for 'no two adjacent' permutation problems.",
        "is_big_concept": False,
    }


def gen_ga_quant_series(rng: random.Random) -> dict[str, Any]:
    a = rng.randint(2, 15)
    d = rng.randint(2, 9)
    n = rng.randint(10, 25)
    total = n * (2 * a + (n - 1) * d) // 2
    return {
        "id": _make_id("ga_quant_series", (a, d, n)),
        "archetype": "ga_quant_series",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Quantitative Aptitude",
        "subtopic": "Series",
        "concept": "Arithmetic progression sum formula",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"An arithmetic progression starts with first term {a} and common difference {d}. What is the SUM of its first {n} terms?",
        "options": None,
        "answer": str(total),
        "explanation": f"S_n = (n/2) * [2a + (n - 1)d] = ({n}/2) * [{2 * a} + {n - 1}*{d}] = {total}.",
        "trap": "Use (n - 1)d, not n*d, inside the AP sum formula.",
        "takeaway": "AP Sum S_n = (n/2) * (first_term + last_term).",
        "is_big_concept": False,
    }


def gen_ga_analytical_clock(rng: random.Random) -> dict[str, Any]:
    h = rng.randint(1, 11)
    m = rng.choice([10, 15, 20, 24, 30, 36, 40, 45, 50])
    angle = abs(30 * h - 5.5 * m)
    smaller = min(angle, 360.0 - angle)
    ans = f"{smaller:g}"
    return {
        "id": _make_id("ga_analytical_clock", (h, m)),
        "archetype": "ga_analytical_clock",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Analytical Aptitude",
        "subtopic": "Numerical relations",
        "concept": "Exact smaller angle between hour and minute clock hands",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"What is the SMALLER angle (in degrees) between the hour hand and the minute hand of a standard 12-hour clock at {h}:{m:02d}?",
        "options": None,
        "answer": ans,
        "explanation": (
            f"Angle = |30*H - 5.5*M| = |30*{h} - 5.5*{m}| = |{30 * h} - {5.5 * m:g}| = {angle:g} degrees.\n"
            f"Smaller angle = min({angle:g}, {360 - angle:g}) = {ans} degrees."
        ),
        "trap": "If |30H - 5.5M| > 180°, subtract from 360° to get the smaller (non-reflex) angle.",
        "takeaway": "Clock hand angle = min(|30H - 5.5M|, 360 - |30H - 5.5M|).",
        "is_big_concept": False,
    }


def gen_ga_analytical_series(rng: random.Random) -> dict[str, Any]:
    # Second-order difference sequence: a_n = p*n^2 + q*n + r
    p = rng.choice([1, 2, 3])
    q_c = rng.randint(-2, 5)
    r = rng.randint(1, 12)
    seq = [p * (i ** 2) + q_c * i + r for i in range(1, 7)]
    shown = seq[:5]
    ans = seq[5]
    diffs = [shown[i + 1] - shown[i] for i in range(4)]
    return {
        "id": _make_id("ga_analytical_series", (p, q_c, r)),
        "archetype": "ga_analytical_series",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Analytical Aptitude",
        "subtopic": "Induction",
        "concept": "Second-order constant-difference number sequence induction",
        "type": "NAT",
        "marks": 1,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"Find the next term in the number sequence: {', '.join(map(str, shown))}, ?",
        "options": None,
        "answer": str(ans),
        "explanation": (
            f"First differences: {diffs}.\n"
            f"Second difference is constant = {2 * p}.\n"
            f"Next difference = {diffs[-1]} + {2 * p} = {diffs[-1] + 2 * p} => next term = {shown[-1]} + {diffs[-1] + 2 * p} = {ans}."
        ),
        "trap": "When first differences are not constant, check second differences before guessing ratios.",
        "takeaway": "Constant second difference 2p corresponds to a quadratic sequence p*n^2 + q*n + r.",
        "is_big_concept": False,
    }


def gen_ga_spatial_cube(rng: random.Random) -> dict[str, Any]:
    n = rng.randint(3, 9)
    faces = rng.choice([0, 1, 2, 3])
    if faces == 0:
        ans = (n - 2) ** 3
        formula = f"(n - 2)^3 = ({n - 2})^3"
    elif faces == 1:
        ans = 6 * ((n - 2) ** 2)
        formula = f"6*(n - 2)^2 = 6*({n - 2})^2"
    elif faces == 2:
        ans = 12 * (n - 2)
        formula = f"12*(n - 2) = 12*({n - 2})"
    else:
        ans = 8
        formula = "8 (one at each corner of the cube)"
    return {
        "id": _make_id("ga_spatial_cube", (n, faces)),
        "archetype": "ga_spatial_cube",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Spatial Aptitude",
        "subtopic": "3D patterns",
        "concept": "Painted cube subdivision spatial counting",
        "type": "NAT",
        "marks": 1,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A solid cube is painted on all 6 outer faces and then cut into {n ** 3} identical smaller cubes "
            f"({n} x {n} x {n}). How many smaller cubes have EXACTLY {faces} painted face(s)?"
        ),
        "options": None,
        "answer": str(ans),
        "explanation": f"For an n x n x n painted cube, cubes with {faces} painted face(s) = {formula} = {ans}.",
        "trap": "Always verify sum: 8 + 12(n-2) + 6(n-2)^2 + (n-2)^3 = n^3.",
        "takeaway": "Painted n^3 cube counts: 3-face=8, 2-face=12(n-2), 1-face=6(n-2)^2, 0-face=(n-2)^3.",
        "is_big_concept": False,
    }


def gen_ga_spatial_transform(rng: random.Random) -> dict[str, Any]:
    x = rng.randint(1, 9)
    y = rng.randint(1, 9)
    if x == y:
        y += 1
    op = rng.choice(["rot90_ccw", "rot90_cw", "reflect_x_then_rot90", "reflect_yx"])
    if op == "rot90_ccw":
        nx, ny = -y, x
        desc = "rotated 90° counter-clockwise about the origin"
        exp = f"90° CCW rotation maps (x, y) -> (-y, x) = ({nx}, {ny})."
    elif op == "rot90_cw":
        nx, ny = y, -x
        desc = "rotated 90° clockwise about the origin"
        exp = f"90° CW rotation maps (x, y) -> (y, -x) = ({nx}, {ny})."
    elif op == "reflect_x_then_rot90":
        # Reflect across x-axis -> (x, -y), then 90° CCW -> (y, x)
        nx, ny = y, x
        desc = "reflected across the x-axis and then rotated 90° counter-clockwise about the origin"
        exp = f"Reflect across x-axis: ({x}, {y}) -> ({x}, {-y}); then 90° CCW: (x', y') -> (-y', x') = ({nx}, {ny})."
    else:
        nx, ny = y, x
        desc = "reflected across the line y = x"
        exp = f"Reflection across y = x swaps coordinates: ({x}, {y}) -> ({nx}, {ny})."

    correct = f"({nx}, {ny})"
    dists = [f"({-nx}, {ny})", f"({nx}, {-ny})", f"({-nx}, {-ny})", f"({ny}, {nx})", f"({-ny}, {-nx})"]
    opts, ans = _build_mcq(rng, correct, dists)
    return {
        "id": _make_id("ga_spatial_transform", (x, y, op)),
        "archetype": "ga_spatial_transform",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Spatial Aptitude",
        "subtopic": "Rotation",
        "concept": "2D rigid coordinate rotation and reflection composition",
        "type": "MCQ",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": f"The point P({x}, {y}) in the 2D Cartesian plane is {desc}. What are the coordinates of the image point P'?",
        "options": opts,
        "answer": ans,
        "explanation": exp,
        "trap": "Transformations do not commute in general — apply reflection and rotation in the exact order stated.",
        "takeaway": "90° CCW: (x,y)->(-y,x); 90° CW: (x,y)->(y,-x); Reflect x-axis: (x,-y); Reflect y=x: (y,x).",
        "is_big_concept": False,
    }


def gen_ga_verbal_item(rng: random.Random) -> dict[str, Any]:
    # Rich curated bank of distinct GATE-grade Verbal Aptitude questions
    verbal_bank = [
        (
            "English grammar",
            "Subject-verb agreement with 'neither...nor'",
            "Neither the professors nor the head of the department _____ willing to postpone the viva.",
            "was", ["were", "are", "have been"],
            "With 'neither...nor', the verb agrees with the CLOSER subject ('the head', singular) => 'was'.",
            "Do not use plural 'were' merely because 'professors' is plural — check the nearer noun.",
        ),
        (
            "English grammar",
            "Subject-verb agreement with parenthetical phrases ('as well as')",
            "The algorithm, as well as its auxiliary data structures, _____ carefully verified before deployment.",
            "was", ["were", "are", "have"],
            "Phrases introduced by 'as well as' are parenthetical; the verb agrees with the main singular subject ('The algorithm') => 'was'.",
            "'As well as' does NOT create a compound plural subject like 'and' does.",
        ),
        (
            "English grammar",
            "Subject-verb agreement with 'one of the + plural noun + who'",
            "She is one of the researchers who _____ contributed significantly to formal verification.",
            "have", ["has", "is", "was"],
            "The relative pronoun 'who' refers to the plural antecedent 'researchers', requiring plural verb 'have'.",
            "Only 'the ONLY one of the researchers who' takes a singular verb.",
        ),
        (
            "Vocabulary",
            "Contextual vocabulary precision",
            "Despite the _____ evidence presented by the defense, the committee reached a unanimous verdict.",
            "scant", ["abundant", "overwhelming", "copious"],
            "'Despite' signals contrast; 'scant' (insufficient/meager) contrasts logically with reaching a unanimous verdict.",
            "Always look for discourse contrast markers like 'despite', 'although', and 'yet'.",
        ),
        (
            "Vocabulary",
            "Academic antonym / contextual fit",
            "The reviewer praised the paper for its _____ exposition, noting that complex proofs were stated without unnecessary jargon.",
            "lucid", ["opaque", "convoluted", "verbose"],
            "'Lucid' means clear and easy to understand, matching the clue 'without unnecessary jargon'.",
            "Avoid choosing 'verbose' (wordy) when the sentence praises clarity and brevity.",
        ),
        (
            "Sentence completion",
            "Logical contrast connectors in sentence completion",
            "Whereas classical heuristics often converge to local optima, simulated annealing probabilistically accepts worse moves _____ escape shallow traps.",
            "in order to", ["despite", "instead of", "lest"],
            "Accepting worse moves is the purpose/mechanism used 'in order to' escape local optima.",
            "'Lest' means 'for fear that' and would reverse the intended logical purpose.",
        ),
        (
            "English grammar",
            "Conditional mood (third conditional)",
            "If the cache line had been aligned properly, the false-sharing bottleneck _____ eliminated.",
            "would have been", ["will be", "would be", "had been"],
            "Third conditional ('If + past perfect') pairs with 'would have + past participle' => 'would have been'.",
            "Never pair 'had been' in the if-clause with 'would be' for purely past counterfactuals.",
        ),
        (
            "Vocabulary",
            "Word meaning in technical context",
            "Because the bug occurred only under rare race conditions, engineers found it exceptionally _____ to reproduce.",
            "elusive", ["trivial", "ubiquitous", "deterministic"],
            "'Elusive' means difficult to catch, find, or reproduce, matching 'rare race conditions'.",
            "'Ubiquitous' means present everywhere — the exact opposite of rare.",
        ),
        (
            "English grammar",
            "Correct preposition usage",
            "The new scheduler is superior _____ the legacy round-robin implementation in tail latency.",
            "to", ["than", "over", "from"],
            "Latin comparative adjectives ('superior', 'inferior', 'prior', 'senior') take the preposition 'to', never 'than'.",
            "Never write 'superior than' in formal English.",
        ),
        (
            "Sentence completion",
            "Cause-and-effect sentence logic",
            "The memory leak remained undetected during short unit tests; _____, it caused production servers to crash after 48 hours.",
            "consequently", ["nonetheless", "similarly", "conversely"],
            "Going undetected in tests directly caused the production crash, requiring a result connector ('consequently').",
            "Distinguish causal ('consequently') from contrastive ('nonetheless') transitions.",
        ),
        (
            "Vocabulary",
            "Verbal analogy",
            "COMPILER : SOURCE CODE :: _____ : _____",
            "INTERPRETER : BYTECODE", ["MONITOR : KEYBOARD", "ROUTER : COPPER", "MOUSE : SCREEN"],
            "A compiler processes/translates source code; similarly, an interpreter processes/executes bytecode.",
            "Match the exact functional relationship (tool -> input artifact it processes).",
        ),
        (
            "Narrative sequencing",
            "Coherent paragraph ordering",
            "Arrange the sentences into a coherent paragraph:\n(1) Consequently, cache misses dropped by 40%.\n(2) Profiling revealed severe spatial locality loss in the matrix loop.\n(3) The engineers reordered the nested loops to traverse rows contiguously.\n(4) Initially, the solver ran far slower than theoretical peak performance.",
            "4 - 2 - 3 - 1", ["2 - 4 - 1 - 3", "4 - 3 - 2 - 1", "3 - 2 - 4 - 1"],
            "Chronological cause-effect flow: problem (4) -> diagnosis (2) -> fix (3) -> outcome (1).",
            "Anchor the opening sentence ('Initially') and the concluding result ('Consequently') first.",
        ),
    ]
    subtopic, concept, q_text, correct, dists, exp, trap = rng.choice(verbal_bank)
    opts, ans = _build_mcq(rng, correct, dists)
    return {
        "id": _make_id("ga_verbal_item", (concept, q_text[:40])),
        "archetype": "ga_verbal_item",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Verbal Aptitude",
        "subtopic": subtopic,
        "concept": concept,
        "type": "MCQ",
        "marks": 1,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": q_text,
        "options": opts,
        "answer": ans,
        "explanation": exp,
        "trap": trap,
        "takeaway": f"GATE Verbal focus: {concept}.",
        "is_big_concept": False,
    }


def gen_ga_quant_prob_urn(rng: random.Random) -> dict[str, Any]:
    red = rng.randint(3, 8)
    blue = rng.randint(3, 8)
    total = red + blue
    # Probability both balls drawn without replacement are RED (in %, rounded to 2 decimal places)
    prob_pct = round((red * (red - 1)) / (total * (total - 1)) * 100.0, 2)
    return {
        "id": _make_id("ga_quant_prob_urn", (red, blue)),
        "archetype": "ga_quant_prob_urn",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Quantitative Aptitude",
        "subtopic": "Probability",
        "concept": "Drawing without replacement (hypergeometric probability)",
        "type": "NAT",
        "marks": 1,
        "difficulty": "intermediate",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"An urn contains {red} red balls and {blue} blue balls. Two balls are drawn at random WITHOUT replacement. "
            f"What is the probability (in %, rounded to 2 decimal places) that BOTH balls are red?"
        ),
        "options": None,
        "answer": f"{prob_pct:g}",
        "explanation": (
            f"Total balls = {total}.\n"
            f"P(both red) = ({red}/{total}) * ({red - 1}/{total - 1}) = {red * (red - 1)} / {total * (total - 1)} = {prob_pct:g}%."
        ),
        "trap": "Without replacement reduces both numerator and denominator by 1 on the second draw.",
        "takeaway": "P(2 red without replacement) = C(R, 2) / C(R + B, 2).",
        "is_big_concept": False,
    }


def gen_ga_quant_ratios(rng: random.Random) -> dict[str, Any]:
    r1 = rng.randint(2, 7)
    r2 = rng.randint(2, 7)
    if r1 == r2:
        r2 += 1
    k = rng.randint(4, 15)
    add_water = rng.choice([10, 12, 15, 18, 20, 24])
    milk = r1 * k
    water = r2 * k
    new_water = water + add_water
    g = math.gcd(milk, new_water)
    ans = f"{milk // g}:{new_water // g}"
    dists = [f"{new_water // g}:{milk // g}", f"{r1}:{r2 + 1}", f"{milk // g}:{(new_water // g) + 1}", f"{(milk // g) + 1}:{new_water // g}"]
    opts, ans_ltr = _build_mcq(rng, ans, dists)
    return {
        "id": _make_id("ga_quant_ratios", (r1, r2, k, add_water)),
        "archetype": "ga_quant_ratios",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Quantitative Aptitude",
        "subtopic": "Ratios",
        "concept": "Ratio update after adding a single component to a mixture",
        "type": "MCQ",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A {(r1 + r2) * k}-liter solution contains acid and water in the ratio {r1}:{r2}. "
            f"If {add_water} liters of pure water are added, what is the NEW ratio of acid to water?"
        ),
        "options": opts,
        "answer": ans_ltr,
        "explanation": (
            f"Initial acid = {milk} L, initial water = {water} L.\n"
            f"After adding {add_water} L water: acid = {milk} L, water = {new_water} L.\n"
            f"Simplified ratio = {milk}:{new_water} = {ans}."
        ),
        "trap": "Acid volume stays invariant when only water is added.",
        "takeaway": "Convert ratios to exact component quantities before applying additions.",
        "is_big_concept": False,
    }


def gen_ga_analytical_direction(rng: random.Random) -> dict[str, Any]:
    # Walk North a, East b, South c -> shortest Euclidean distance from origin (Pythagorean triples!)
    triples = [(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17), (9, 12, 15), (7, 24, 25), (12, 16, 20)]
    dx, dy, hyp = rng.choice(triples)
    extra = rng.randint(2, 10)
    north = dy + extra
    east = dx
    south = extra
    return {
        "id": _make_id("ga_analytical_direction", (north, east, south)),
        "archetype": "ga_analytical_direction",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Analytical Aptitude",
        "subtopic": "Logical reasoning",
        "concept": "Net orthogonal displacement and Euclidean distance",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A robot starts at the origin, moves {north} m North, turns right and moves {east} m East, "
            f"and then turns right and moves {south} m South. What is its shortest straight-line distance (in meters) from the starting point?"
        ),
        "options": None,
        "answer": str(hyp),
        "explanation": (
            f"Net North displacement = {north} - {south} = {dy} m; net East displacement = {east} m.\n"
            f"Shortest distance = sqrt({dy}^2 + {east}^2) = sqrt({dy ** 2 + east ** 2}) = {hyp} m."
        ),
        "trap": "Shortest distance is the Euclidean hypotenuse, NOT total distance walked.",
        "takeaway": "Resolve directional walks into net (East-West, North-South) vector components.",
        "is_big_concept": False,
    }


def gen_ga_spatial_folding(rng: random.Random) -> dict[str, Any]:
    folds = rng.choice([2, 3, 4])
    punches = rng.choice([1, 2, 3])
    holes = punches * (2 ** folds)
    return {
        "id": _make_id("ga_spatial_folding", (folds, punches)),
        "archetype": "ga_spatial_folding",
        "subject": GENERAL_APTITUDE_SUBJECT,
        "topic": "Spatial Aptitude",
        "subtopic": "Paper folding",
        "concept": "Multiplicative symmetry of holes across repeated paper folds",
        "type": "NAT",
        "marks": 1,
        "difficulty": "foundation",
        "source": "GATE-STYLE PRACTICE QUESTION",
        "q": (
            f"A square sheet of paper is folded cleanly in half {folds} consecutive times (creating {2 ** folds} overlapping layers). "
            f"If {punches} non-overlapping hole(s) are punched strictly in the interior of the folded packet (not touching any fold crease), "
            f"how many holes appear when the sheet is completely unfolded?"
        ),
        "options": None,
        "answer": str(holes),
        "explanation": f"Each fold doubles the number of layers: {folds} folds = 2^{folds} = {2 ** folds} layers.\n{punches} interior punch(es) create {punches} * {2 ** folds} = {holes} distinct holes.",
        "trap": "Interior punches never merge across creases; punches ON a crease merge into half as many larger holes.",
        "takeaway": "k clean folds + p strictly interior punches => p * 2^k holes.",
        "is_big_concept": False,
    }


# ==============================================================================
# REGISTRY & DYNAMIC GENERATION API
# ==============================================================================

ARCHETYPE_REGISTRY: list[tuple[str, str, str, Callable[[random.Random], dict[str, Any]]]] = [
    # (archetype_name, subject, topic, generator_fn)
    ("em_euler_totient", "Engineering Mathematics", "Discrete Mathematics", gen_em_euler_totient),
    ("em_planar_edges", "Engineering Mathematics", "Discrete Mathematics", gen_em_planar_edges),
    ("em_relations_count", "Engineering Mathematics", "Discrete Mathematics", gen_em_relations_count),
    ("em_genfunc_coeff", "Engineering Mathematics", "Discrete Mathematics", gen_em_genfunc_coeff),
    ("em_recurrence", "Engineering Mathematics", "Discrete Mathematics", gen_em_recurrence),
    ("em_matrix_eigen_poly", "Engineering Mathematics", "Linear Algebra", gen_em_matrix_eigen_poly),
    ("em_calculus_extrema", "Engineering Mathematics", "Calculus", gen_em_calculus_extrema),
    ("em_bayes_test", "Engineering Mathematics", "Probability and Statistics", gen_em_bayes_test),
    ("em_variance_linear", "Engineering Mathematics", "Probability and Statistics", gen_em_variance_linear),
    ("dl_ieee754", "Digital Logic", "Number Representation and Arithmetic", gen_dl_ieee754),
    ("dl_ripple_counter", "Digital Logic", "Digital Circuits", gen_dl_ripple_counter),
    ("dl_radix_equation", "Digital Logic", "Number Representation and Arithmetic", gen_dl_radix_equation),
    ("dl_boolean_props", "Digital Logic", "Boolean Algebra and Minimization", gen_dl_boolean_props),
    ("coa_cache_fields", "Computer Organization and Architecture", "Memory Organization", gen_coa_cache_fields),
    ("coa_amat", "Computer Organization and Architecture", "Memory Organization", gen_coa_amat),
    ("coa_pipeline", "Computer Organization and Architecture", "I/O and Pipelining", gen_coa_pipeline),
    ("coa_dma", "Computer Organization and Architecture", "I/O and Pipelining", gen_coa_dma),
    ("coa_expanding_opcode", "Computer Organization and Architecture", "Instructions and Control Unit", gen_coa_expanding_opcode),
    ("pds_2d_array", "Programming and Data Structures", "Linear Data Structures", gen_pds_2d_array),
    ("pds_catalan_trees", "Programming and Data Structures", "Non-Linear Data Structures", gen_pds_catalan_trees),
    ("pds_c_recursion", "Programming and Data Structures", "C Programming", gen_pds_c_recursion),
    ("pds_heap", "Programming and Data Structures", "Non-Linear Data Structures", gen_pds_heap),
    ("algo_hash_probing", "Algorithms", "Searching, Sorting, and Hashing", gen_algo_hash_probing),
    ("algo_master_theorem", "Algorithms", "Asymptotic Complexity", gen_algo_master_theorem),
    ("algo_mcm_dp", "Algorithms", "Algorithm Design Techniques", gen_algo_mcm_dp),
    ("algo_mst_kruskal", "Algorithms", "Graph Algorithms", gen_algo_mst_kruskal),
    ("toc_dfa_states", "Theory of Computation", "Regular Languages", gen_toc_dfa_states),
    ("toc_decidability_msq", "Theory of Computation", "Computability and Undecidability", gen_toc_decidability_msq),
    ("cd_dag_nodes", "Compiler Design", "Runtime and Intermediate Code", gen_cd_dag_nodes),
    ("cd_sethi_ullman", "Compiler Design", "Code Optimization and Data Flow", gen_cd_sethi_ullman),
    ("os_cpu_rr", "Operating Systems", "Processes and Scheduling", gen_os_cpu_rr),
    ("os_page_replacement", "Operating Systems", "Memory and Storage", gen_os_page_replacement),
    ("os_tlb_emat", "Operating Systems", "Memory and Storage", gen_os_tlb_emat),
    ("os_disk_scheduling", "Operating Systems", "Processes and Scheduling", gen_os_disk_scheduling),
    ("os_deadlock_min_res", "Operating Systems", "Synchronization and Deadlocks", gen_os_deadlock_min_res),
    ("db_btree_order", "Databases", "Storage and Indexing", gen_db_btree_order),
    ("db_candidate_keys", "Databases", "Database Design", gen_db_candidate_keys),
    ("db_serializability", "Databases", "Transactions", gen_db_serializability),
    ("cn_subnet_cidr", "Computer Networks", "Network Layer and Routing", gen_cn_subnet_cidr),
    ("cn_ipv4_frag", "Computer Networks", "Network Layer and Routing", gen_cn_ipv4_frag),
    ("cn_csmacd", "Computer Networks", "Data Link Layer", gen_cn_csmacd),
    ("cn_tcp_cwnd", "Computer Networks", "Transport and Application Layers", gen_cn_tcp_cwnd),
    ("cn_sliding_window", "Computer Networks", "Layering and Switching", gen_cn_sliding_window),
    ("ga_quant_percent", GENERAL_APTITUDE_SUBJECT, "Quantitative Aptitude", gen_ga_quant_percent),
    ("ga_quant_log", GENERAL_APTITUDE_SUBJECT, "Quantitative Aptitude", gen_ga_quant_log),
    ("ga_quant_pnc", GENERAL_APTITUDE_SUBJECT, "Quantitative Aptitude", gen_ga_quant_pnc),
    ("ga_quant_series", GENERAL_APTITUDE_SUBJECT, "Quantitative Aptitude", gen_ga_quant_series),
    ("ga_quant_prob_urn", GENERAL_APTITUDE_SUBJECT, "Quantitative Aptitude", gen_ga_quant_prob_urn),
    ("ga_quant_ratios", GENERAL_APTITUDE_SUBJECT, "Quantitative Aptitude", gen_ga_quant_ratios),
    ("ga_analytical_clock", GENERAL_APTITUDE_SUBJECT, "Analytical Aptitude", gen_ga_analytical_clock),
    ("ga_analytical_series", GENERAL_APTITUDE_SUBJECT, "Analytical Aptitude", gen_ga_analytical_series),
    ("ga_analytical_direction", GENERAL_APTITUDE_SUBJECT, "Analytical Aptitude", gen_ga_analytical_direction),
    ("ga_spatial_cube", GENERAL_APTITUDE_SUBJECT, "Spatial Aptitude", gen_ga_spatial_cube),
    ("ga_spatial_transform", GENERAL_APTITUDE_SUBJECT, "Spatial Aptitude", gen_ga_spatial_transform),
    ("ga_spatial_folding", GENERAL_APTITUDE_SUBJECT, "Spatial Aptitude", gen_ga_spatial_folding),
    ("ga_verbal_item", GENERAL_APTITUDE_SUBJECT, "Verbal Aptitude", gen_ga_verbal_item),
]


def generate_fresh_question(
    sent_ids: set[str],
    sent_hashes: set[str],
    subject: str | None = None,
    topic: str | None = None,
    exclude_archetypes: set[str] | None = None,
    seed: int | None = None,
    max_attempts: int = 80,
) -> dict[str, Any] | None:
    """Generate a single validated, strictly unseen GATE question matching optional filters."""
    from gate_validator import compute_question_hash

    rng = random.Random(seed) if seed is not None else random.Random()
    excl = exclude_archetypes or set()

    def _filter_registry(req_subj: str | None, req_top: str | None, respect_excl: bool) -> list[tuple[str, str, str, Callable]]:
        out = []
        for arch, s, t, fn in ARCHETYPE_REGISTRY:
            if req_subj and s != req_subj:
                continue
            if req_top and t != req_top:
                continue
            if respect_excl and arch in excl:
                continue
            out.append((arch, s, t, fn))
        return out

    # Progressive relaxation of topic/archetype filters (NEVER relaxes duplicate exclusion!)
    candidate_groups = [
        _filter_registry(subject, topic, True),
        _filter_registry(subject, None, True),
        _filter_registry(subject, topic, False),
        _filter_registry(subject, None, False),
    ]
    if subject != GENERAL_APTITUDE_SUBJECT:
        # Also allow any CS subject if a single subject's archetypes are temporarily saturated
        cs_only = [
            entry for entry in ARCHETYPE_REGISTRY
            if entry[1] in CS_SECTIONS and entry[0] not in excl
        ]
        cs_all = [entry for entry in ARCHETYPE_REGISTRY if entry[1] in CS_SECTIONS]
        candidate_groups.extend([cs_only, cs_all])

    for group in candidate_groups:
        if not group:
            continue
        shuffled = list(group)
        rng.shuffle(shuffled)
        for attempt in range(max_attempts):
            arch, _, _, fn = shuffled[attempt % len(shuffled)]
            try:
                q = fn(rng)
            except Exception:
                continue
            qid = q.get("id", "")
            qhash = compute_question_hash(q.get("q", ""))
            if qid in sent_ids or qhash in sent_hashes:
                continue
            if validate_question(q):
                continue
            return q
    return None
