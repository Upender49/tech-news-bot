"""gate_resources.py — Verified Learning Resource Lookup for Big GATE Concepts.

Handles:
1. Detecting whether an explanation is short (inline in Telegram) or long/complex (concise summary + verified learning link).
2. Looking up curated, verified topic-specific educational URLs (NPTEL, MIT OCW, GeeksforGeeks, CP-Algorithms, etc.).
3. Never fabricating URLs: if no verified resource exists, falls back cleanly to an inline explanation.
"""

from typing import Any

# Character threshold above which an explanation is considered "long"
LONG_EXPLANATION_CHAR_THRESHOLD = 420

# Curated, verified topic-specific learning resources mapped by official subtopic name.
# Every entry points to a real, established educational page for that exact concept.
VERIFIED_RESOURCES: dict[str, dict[str, str]] = {
    # Section 1: Engineering Mathematics
    "Propositional logic": {
        "title": "GeeksforGeeks — Propositional Logic",
        "url": "https://www.geeksforgeeks.org/proposition-logic/",
        "learn_prompt": "Review logical connectives, equivalences, tautologies, and inference rules.",
        "focus_on": "Implication equivalences, De Morgan's laws, and normal forms (CNF/DNF).",
    },
    "First-order logic": {
        "title": "GeeksforGeeks — Predicates and Quantifiers",
        "url": "https://www.geeksforgeeks.org/predicates-and-quantifiers-set-1/",
        "learn_prompt": "Study universal/existential quantifiers, negation rules, and quantifier order.",
        "focus_on": "Scope of quantifiers and translating English statements into FOL.",
    },
    "Partial orders": {
        "title": "GeeksforGeeks — Partial Orders and Lattices",
        "url": "https://www.geeksforgeeks.org/discrete-mathematics-hasse-diagrams/",
        "learn_prompt": "Review reflexive, antisymmetric, transitive relations and Hasse diagrams.",
        "focus_on": "Maximal/minimal elements, greatest/least bounds, and LUB/GLB.",
    },
    "Lattices": {
        "title": "GeeksforGeeks — Lattices in Discrete Mathematics",
        "url": "https://www.geeksforgeeks.org/lattices-in-discrete-mathematics/",
        "learn_prompt": "Study join/meet semilattices, bounded, distributive, and complemented lattices.",
        "focus_on": "Checking whether a Hasse diagram forms a lattice or Boolean algebra.",
    },
    "Groups": {
        "title": "GeeksforGeeks — Group Theory",
        "url": "https://www.geeksforgeeks.org/group-theory-in-mathematics/",
        "learn_prompt": "Review closure, associativity, identity, inverse, subgroups, and Lagrange's theorem.",
        "focus_on": "Order of elements, cyclic groups, and subgroup order divisibility.",
    },
    "Graph connectivity": {
        "title": "CP-Algorithms — Bridges, Articulation Points & Connectivity",
        "url": "https://cp-algorithms.com/graph/bridge-searching.html",
        "learn_prompt": "Understand vertex/edge connectivity, cut vertices, and bridges in graphs.",
        "focus_on": "Relationship between min degree, edge connectivity, and vertex connectivity.",
    },
    "Matching": {
        "title": "GeeksforGeeks — Maximum Bipartite Matching",
        "url": "https://www.geeksforgeeks.org/maximum-bipartite-matching/",
        "learn_prompt": "Study matchings, augmenting paths, Hall's Marriage Theorem, and Konig's theorem.",
        "focus_on": "Perfect matching conditions and max matching vs min vertex cover in bipartite graphs.",
    },
    "Graph colouring": {
        "title": "GeeksforGeeks — Graph Coloring and Chromatic Number",
        "url": "https://www.geeksforgeeks.org/graph-coloring-applications/",
        "learn_prompt": "Review proper vertex colouring, chromatic number, and Brooks' theorem.",
        "focus_on": "Chromatic numbers of bipartite, planar, cycle, and complete graphs.",
    },
    "Recurrence relations": {
        "title": "GeeksforGeeks — Solving Recurrence Relations",
        "url": "https://www.geeksforgeeks.org/how-to-analyse-complexity-of-recurrence-relation/",
        "learn_prompt": "Master characteristic equations, Master Theorem, and recursion tree methods.",
        "focus_on": "Homogeneous vs non-homogeneous linear recurrences and extended Master Theorem.",
    },
    "Generating functions": {
        "title": "MIT OpenCourseWare — Generating Functions (6.042J)",
        "url": "https://ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-fall-2010/",
        "learn_prompt": "Study ordinary generating functions (OGF) and extracting coefficients via partial fractions.",
        "focus_on": "Closed-form series for geometric, binomial, and shifted sequences.",
    },
    "Eigenvalues": {
        "title": "MIT OpenCourseWare — Eigenvalues and Eigenvectors (18.06)",
        "url": "https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/",
        "learn_prompt": "Review characteristic polynomials, trace/determinant identities, and Cayley-Hamilton.",
        "focus_on": "Eigenvalues of A^k, A^-1, polynomial f(A), and symmetric/orthogonal matrices.",
    },
    "Eigenvectors": {
        "title": "MIT OpenCourseWare — Eigenvalues and Eigenvectors (18.06)",
        "url": "https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/",
        "learn_prompt": "Study algebraic vs geometric multiplicity and diagonalizability.",
        "focus_on": "Linear independence of eigenvectors for distinct eigenvalues.",
    },
    "LU decomposition": {
        "title": "GeeksforGeeks — LU Decomposition",
        "url": "https://www.geeksforgeeks.org/l-u-decomposition-system-linear-equations/",
        "learn_prompt": "Understand factoring A = LU and solving Ly = b, Ux = y.",
        "focus_on": "Existence conditions (non-zero leading principal minors) and operation count.",
    },
    "Bayes' theorem": {
        "title": "GeeksforGeeks — Bayes' Theorem",
        "url": "https://www.geeksforgeeks.org/bayes-theorem-for-conditional-probability/",
        "learn_prompt": "Review law of total probability and posterior probability updates.",
        "focus_on": "Setting up prior, likelihood, and total evidence denominator carefully.",
    },
    "Normal distribution": {
        "title": "GeeksforGeeks — Normal Distribution",
        "url": "https://www.geeksforgeeks.org/normal-distribution/",
        "learn_prompt": "Study Gaussian PDF, z-score standardization, and empirical 68-95-99.7 rule.",
        "focus_on": "Symmetry around mean and linear combinations of independent normal RVs.",
    },
    "Poisson distribution": {
        "title": "GeeksforGeeks — Poisson Distribution",
        "url": "https://www.geeksforgeeks.org/poisson-distribution/",
        "learn_prompt": "Review Poisson PMF, mean = variance = lambda, and sum of independent Poisson RVs.",
        "focus_on": "Computing P(X = k) and approximating Binomial(n, p) for large n, small p.",
    },
    "Exponential distribution": {
        "title": "GeeksforGeeks — Exponential Distribution",
        "url": "https://www.geeksforgeeks.org/exponential-distribution/",
        "learn_prompt": "Study memoryless property, PDF/CDF, mean 1/lambda, and variance 1/lambda^2.",
        "focus_on": "Memoryless property P(X > s + t | X > s) = P(X > t) and minimum of exponentials.",
    },

    # Section 2: Digital Logic
    "Karnaugh maps": {
        "title": "GeeksforGeeks — K-Map Minimization & Essential Prime Implicants",
        "url": "https://www.geeksforgeeks.org/introduction-of-k-map-karnaugh-map/",
        "learn_prompt": "Review K-map grouping rules, don't-care conditions, and EPI identification.",
        "focus_on": "Distinguishing prime implicants vs essential prime implicants and redundant groups.",
    },
    "Floating-point representation": {
        "title": "GeeksforGeeks — IEEE 754 Floating-Point Representation",
        "url": "https://www.geeksforgeeks.org/ieee-standard-754-floating-point-numbers/",
        "learn_prompt": "Study sign, biased exponent (bias 127/1023), normalized vs denormalized numbers.",
        "focus_on": "Decoding hex to decimal, smallest/largest normalized values, and special values (NaN/Inf).",
    },
    "Sequential circuit design": {
        "title": "GeeksforGeeks — Sequential Circuits & Counters",
        "url": "https://www.geeksforgeeks.org/introduction-of-sequential-circuits/",
        "learn_prompt": "Review SR/JK/D/T flip-flop characteristic and excitation tables, and mod-N counters.",
        "focus_on": "State transitions, ripple vs synchronous counter frequency division, and Mealy/Moore FSMs.",
    },

    # Section 3: Computer Organization and Architecture
    "Cache memory mapping": {
        "title": "GeeksforGeeks — Cache Memory Mapping Techniques",
        "url": "https://www.geeksforgeeks.org/cache-memory-in-computer-organization/",
        "learn_prompt": "Study direct, fully associative, and k-way set-associative address decomposition.",
        "focus_on": "Tag/Index/Offset bit calculations, tag directory size, and write-through vs write-back.",
    },
    "Instruction pipelining": {
        "title": "GeeksforGeeks — Instruction Pipelining & Speedup",
        "url": "https://www.geeksforgeeks.org/computer-organization-and-architecture-pipelining-set-1-execution-stages-and-throughput/",
        "learn_prompt": "Review k-stage pipeline clock cycle, latency, throughput, and speedup formulas.",
        "focus_on": "Non-uniform stage delays + latch overhead, and CPI with stall cycles.",
    },
    "Pipeline hazards": {
        "title": "GeeksforGeeks — Pipeline Hazards & Forwarding",
        "url": "https://www.geeksforgeeks.org/computer-organization-and-architecture-pipelining-set-2-dependencies-and-data-hazard/",
        "learn_prompt": "Study structural, data (RAW/WAR/WAW), and control hazards with operand forwarding.",
        "focus_on": "Load-use stall cycles even with forwarding, and branch penalty calculations.",
    },
    "DMA": {
        "title": "GeeksforGeeks — Direct Memory Access (DMA)",
        "url": "https://www.geeksforgeeks.org/direct-memory-access-dma-controller-in-computer-architecture/",
        "learn_prompt": "Review burst mode, cycle stealing, and transparent DMA transfer overhead.",
        "focus_on": "Calculating CPU stall percentage during cycle-stealing DMA transfers.",
    },

    # Section 4: Programming and Data Structures
    "Programming in C": {
        "title": "GeeksforGeeks — C Pointers, Storage Classes & Undefined Behaviour",
        "url": "https://www.geeksforgeeks.org/c-pointers/",
        "learn_prompt": "Study pointer arithmetic, 2D array decay, static/extern scope, and evaluation order.",
        "focus_on": "Tracing pointer indirection, sizeof behavior, and static variable persistence across calls.",
    },
    "Binary heaps": {
        "title": "GeeksforGeeks — Binary Heap Operations & Complexity",
        "url": "https://www.geeksforgeeks.org/binary-heap/",
        "learn_prompt": "Review array representation, build-heap O(n) analysis, insert, and extract-max/min.",
        "focus_on": "Leaf node index range [floor(n/2)+1 .. n] and heapify worst-case comparisons.",
    },
    "Binary Search Trees": {
        "title": "GeeksforGeeks — Binary Search Tree Properties",
        "url": "https://www.geeksforgeeks.org/binary-search-tree-data-structure/",
        "learn_prompt": "Study BST invariant, valid search sequences, deletion cases, and Catalan counts.",
        "focus_on": "Inorder traversal property, predecessor/successor, and AVL rotation heights.",
    },

    # Section 5: Algorithms
    "Dynamic programming": {
        "title": "CP-Algorithms — Introduction to Dynamic Programming",
        "url": "https://cp-algorithms.com/dynamic_programming/intro-to-dp.html",
        "learn_prompt": "Review optimal substructure, overlapping subproblems, MCM, LCS, and 0/1 Knapsack.",
        "focus_on": "State transition recurrences, DP table dimensions, and time/space complexity.",
    },
    "Asymptotic worst-case time complexity": {
        "title": "GeeksforGeeks — Master Theorem & Asymptotic Analysis",
        "url": "https://www.geeksforgeeks.org/advanced-master-theorem-for-divide-and-conquer-recurrences/",
        "learn_prompt": "Study Big-O, Theta, Omega, growth rate hierarchy, and extended Master Theorem.",
        "focus_on": "Comparing exponential, polynomial, and polylogarithmic growth rates.",
    },
    "Minimum spanning trees": {
        "title": "CP-Algorithms — Minimum Spanning Trees (Kruskal & Prim)",
        "url": "https://cp-algorithms.com/graph/mst_kruskal.html",
        "learn_prompt": "Review cut property, cycle property, uniqueness conditions, and Union-Find complexity.",
        "focus_on": "Effect of adding/modifying edge weights on MST uniqueness and total weight.",
    },
    "Shortest paths": {
        "title": "CP-Algorithms — Dijkstra and Bellman-Ford Algorithms",
        "url": "https://cp-algorithms.com/graph/dijkstra.html",
        "learn_prompt": "Study Dijkstra, Bellman-Ford, and Floyd-Warshall preconditions and complexities.",
        "focus_on": "Behavior with negative edge weights, negative cycles, and binary heap vs array priority queues.",
    },
    "Hashing": {
        "title": "GeeksforGeeks — Hashing & Open Addressing",
        "url": "https://www.geeksforgeeks.org/hashing-set-3-open-addressing/",
        "learn_prompt": "Review chaining, linear/quadratic probing, double hashing, and load factor.",
        "focus_on": "Primary/secondary clustering and expected probe counts under uniform hashing.",
    },

    # Section 6: Theory of Computation
    "Finite automata": {
        "title": "GeeksforGeeks — DFA Minimization & Myhill-Nerode Theorem",
        "url": "https://www.geeksforgeeks.org/minimization-of-dfa/",
        "learn_prompt": "Study DFA/NFA equivalence, subset construction, and Myhill-Nerode equivalence classes.",
        "focus_on": "Computing exact minimum states for divisibility and substring/suffix languages.",
    },
    "Pumping lemma": {
        "title": "GeeksforGeeks — Pumping Lemma for Regular and CF Languages",
        "url": "https://www.geeksforgeeks.org/pumping-lemma-in-theory-of-computation/",
        "learn_prompt": "Review how pumping lemma proves non-regularity/non-context-freeness by contradiction.",
        "focus_on": "Why pumping lemma is a necessary (not sufficient) condition for regularity.",
    },
    "Context-free languages": {
        "title": "GeeksforGeeks — Closure & Decision Properties of CFLs",
        "url": "https://www.geeksforgeeks.org/closure-properties-of-context-free-languages/",
        "learn_prompt": "Study closure tables for Regular, DCFL, CFL, REC, and RE languages.",
        "focus_on": "CFL intersection with Regular = CFL, DCFL closed under complement, CFL not closed under intersection.",
    },
    "Turing machines": {
        "title": "GeeksforGeeks — Turing Machines & Chomsky Hierarchy",
        "url": "https://www.geeksforgeeks.org/turing-machine-in-toc/",
        "learn_prompt": "Review Turing-decidable (REC) vs Turing-recognizable (RE) languages and closure.",
        "focus_on": "A language is REC iff both L and complement(L) are RE.",
    },
    "Undecidability": {
        "title": "GeeksforGeeks — Undecidability & Rice's Theorem",
        "url": "https://www.geeksforgeeks.org/decidable-and-undecidable-problems-in-theory-of-computation/",
        "learn_prompt": "Study Halting Problem, PCP, reductions, and Rice's Theorem.",
        "focus_on": "Distinguishing decidable syntactic properties from undecidable semantic language properties.",
    },

    # Section 7: Compiler Design
    "Parsing": {
        "title": "GeeksforGeeks — LL(1), SLR(1), LALR(1) and CLR(1) Parsers",
        "url": "https://www.geeksforgeeks.org/first-and-follow-in-compiler-design/",
        "learn_prompt": "Review FIRST/FOLLOW computation, LL(1) conflicts, and LR parser hierarchy.",
        "focus_on": "LR(0) < SLR(1) < LALR(1) < CLR(1) power hierarchy and state-merging R-R conflicts.",
    },
    "Syntax-directed translation": {
        "title": "GeeksforGeeks — Syntax Directed Translation (S & L-Attributed)",
        "url": "https://www.geeksforgeeks.org/s-attributed-and-l-attributed-sdts-in-syntax-directed-translation/",
        "learn_prompt": "Study synthesized vs inherited attributes and dependency graphs.",
        "focus_on": "Evaluating S-attributed SDDs bottom-up and L-attributed SDDs left-to-right.",
    },
    "Liveness analysis": {
        "title": "GeeksforGeeks — Data Flow Analysis & Liveness",
        "url": "https://www.geeksforgeeks.org/data-flow-analysis-compiler/",
        "learn_prompt": "Review backward data flow equations: IN[B] = use[B] U (OUT[B] - def[B]).",
        "focus_on": "Computing live variables across basic blocks in a Control Flow Graph (CFG).",
    },

    # Section 8: Operating Systems
    "CPU scheduling": {
        "title": "GeeksforGeeks — CPU Scheduling Algorithms",
        "url": "https://www.geeksforgeeks.org/cpu-scheduling-in-operating-systems/",
        "learn_prompt": "Study FCFS, SJF, SRTF, Priority, and Round Robin Gantt chart tracing.",
        "focus_on": "TAT = CT - AT, WT = TAT - BT, and ready queue ordering during preemption.",
    },
    "Synchronization": {
        "title": "GeeksforGeeks — Semaphores & Process Synchronization",
        "url": "https://www.geeksforgeeks.org/semaphores-in-process-synchronization/",
        "learn_prompt": "Review critical section requirements, Peterson's solution, semaphores, and monitors.",
        "focus_on": "Mutual exclusion, progress, bounded waiting, and semaphore ordering traps.",
    },
    "Deadlocks": {
        "title": "GeeksforGeeks — Deadlock Detection & Banker's Algorithm",
        "url": "https://www.geeksforgeeks.org/bankers-algorithm-in-operating-system-2/",
        "learn_prompt": "Study Coffman conditions, Resource Allocation Graphs, and safe-state checks.",
        "focus_on": "Minimum resources to avoid deadlock: sum(max_i - 1) + 1, and unsafe vs deadlocked states.",
    },
    "Virtual memory": {
        "title": "GeeksforGeeks — Virtual Memory, Multi-Level Paging & TLB",
        "url": "https://www.geeksforgeeks.org/virtual-memory-in-operating-system/",
        "learn_prompt": "Review multi-level page tables, TLB EMAT, and page replacement (FIFO/LRU/Optimal).",
        "focus_on": "TLB miss memory accesses in k-level paging and Belady's anomaly in FIFO.",
    },

    # Section 9: Databases
    "Normal forms": {
        "title": "GeeksforGeeks — Normalization (1NF, 2NF, 3NF, BCNF)",
        "url": "https://www.geeksforgeeks.org/normal-forms-in-dbms/",
        "learn_prompt": "Review attribute closure, candidate keys, lossless join, and dependency preservation.",
        "focus_on": "Testing 3NF vs BCNF conditions and checking lossless decomposition via common superkey.",
    },
    "B+ trees": {
        "title": "GeeksforGeeks — B+ Tree Structure & Order Calculations",
        "url": "https://www.geeksforgeeks.org/introduction-of-b-tree/",
        "learn_prompt": "Study internal vs leaf node layout, order calculations, and node splitting.",
        "focus_on": "Internal node inequality p*P + (p-1)*K <= B vs leaf node record pointer layout.",
    },
    "Transactions": {
        "title": "GeeksforGeeks — Conflict & View Serializability",
        "url": "https://www.geeksforgeeks.org/conflict-serializability-in-dbms/",
        "learn_prompt": "Review precedence graphs, blind writes, and recoverable/cascadeless/strict schedules.",
        "focus_on": "Cycle detection in precedence graphs and strict 2PL guarantees.",
    },
    "Concurrency control": {
        "title": "GeeksforGeeks — Two-Phase Locking & Timestamp Ordering",
        "url": "https://www.geeksforgeeks.org/two-phase-locking-protocol/",
        "learn_prompt": "Study Basic 2PL, Strict 2PL, Rigorous 2PL, Thomas Write Rule, and deadlock freedom.",
        "focus_on": "Which protocols guarantee conflict serializability, cascadelessness, and deadlock freedom.",
    },

    # Section 10: Computer Networks
    "CIDR notation": {
        "title": "GeeksforGeeks — CIDR Notation & Subnetting",
        "url": "https://www.geeksforgeeks.org/classless-inter-domain-routing-cidr/",
        "learn_prompt": "Review subnet masks, longest prefix match, route aggregation, and usable host counts.",
        "focus_on": "Block alignment rules for supernetting and 2^(32-prefix) - 2 usable hosts.",
    },
    "IP fragmentation": {
        "title": "GeeksforGeeks — IPv4 Fragmentation & Offset Calculations",
        "url": "https://www.geeksforgeeks.org/fragmentation-network-layer/",
        "learn_prompt": "Study MTU, header length, MF flag, and 8-byte aligned fragment offsets.",
        "focus_on": "Payload per fragment must be a multiple of 8 bytes; offset = start_byte / 8.",
    },
    "TCP congestion control": {
        "title": "GeeksforGeeks — TCP Congestion Control (Tahoe & Reno)",
        "url": "https://www.geeksforgeeks.org/tcp-congestion-control/",
        "learn_prompt": "Study Slow Start, Congestion Avoidance (AIMD), Fast Retransmit, and Fast Recovery.",
        "focus_on": "cwnd/ssthresh updates on timeout vs 3 duplicate ACKs.",
    },
    "Medium Access Control": {
        "title": "GeeksforGeeks — CSMA/CD & ALOHA Efficiency",
        "url": "https://www.geeksforgeeks.org/csma-cd-carrier-sense-multiple-access-with-collision-detection/",
        "learn_prompt": "Review Pure/Slotted ALOHA throughput, CSMA/CD minimum frame size, and backoff.",
        "focus_on": "Tt >= 2*Tp condition and Ethernet efficiency 1 / (1 + 6.44*a).",
    },
}


def is_long_explanation(question: dict[str, Any]) -> bool:
    """Return True if the explanation is long/complex and benefits from a learning resource link."""
    if question.get("is_big_concept") is True:
        return True
    explanation = question.get("explanation", "")
    return len(explanation) > LONG_EXPLANATION_CHAR_THRESHOLD


def get_learning_resource(question: dict[str, Any]) -> dict[str, str] | None:
    """Look up a verified learning resource for the question's subtopic or explicit metadata.

    Never fabricates URLs. Returns None if no verified resource is available.
    """
    subtopic = question.get("subtopic", "")
    # 1. Curated verified resource by official subtopic
    if subtopic in VERIFIED_RESOURCES:
        return VERIFIED_RESOURCES[subtopic]

    # 2. Explicit verified reference URL stored on the question itself
    ref_url = question.get("reference_url")
    if ref_url and isinstance(ref_url, str) and ref_url.startswith("https://"):
        return {
            "title": "Verified Reference Article",
            "url": ref_url,
            "learn_prompt": f"Review the fundamentals and worked examples of {subtopic or question.get('topic', 'this concept')}.",
            "focus_on": question.get("concept", "Core definitions, formulas, and GATE edge cases."),
        }

    return None


def make_short_explanation(question: dict[str, Any], max_chars: int = 340) -> str:
    """Produce a concise, self-contained summary when linking out to a learning resource."""
    short = question.get("short_explanation")
    if short:
        return short

    full = question.get("explanation", "").strip()
    if len(full) <= max_chars:
        return full

    # Keep complete lines up to max_chars so we never truncate mid-formula
    lines = full.splitlines()
    kept: list[str] = []
    total = 0
    for line in lines:
        if total + len(line) + 1 > max_chars and kept:
            break
        kept.append(line)
        total += len(line) + 1
    return "\n".join(kept).strip()
