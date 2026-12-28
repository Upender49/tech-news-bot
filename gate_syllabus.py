"""Official GATE 2027 CSE & IT Syllabus Tree, Weights, and Structured Tracker.

Authoritative Source: Exact GATE 2027 CSE syllabus (Sections 1-10) + General Aptitude.
General Aptitude is maintained strictly as a separate subject and never mixed into the 10 CS sections.

Note: Historical weights are estimated from GATE CSE 2018-2025 papers to guide prioritization,
not guaranteed allocations for GATE 2027.
"""

from typing import Any

# Ordered list of the exact 10 CS syllabus sections
CS_SECTIONS: list[str] = [
    "Engineering Mathematics",
    "Digital Logic",
    "Computer Organization and Architecture",
    "Programming and Data Structures",
    "Algorithms",
    "Theory of Computation",
    "Compiler Design",
    "Operating Systems",
    "Databases",
    "Computer Networks",
]

GENERAL_APTITUDE_SUBJECT = "General Aptitude"

# Authoritative GATE 2027 CSE Syllabus
# Structure:
#   subject -> {
#       "section_number": int (1-10 for CS, 0 for GA),
#       "historical_weight": float (estimated avg marks out of 100 from past papers),
#       "historical_frequency": float (1.0 - 10.0 relative frequency score),
#       "tier": int (0=GA continuous, 1=High-value core, 2=High-yield core, 3=High-ROI scoring),
#       "prerequisites": list[str],
#       "topics": { topic_name: [exact_subtopics...] }
#   }
GATE_SYLLABUS: dict[str, dict[str, Any]] = {
    "Engineering Mathematics": {
        "section_number": 1,
        "historical_weight": 14.2,
        "historical_frequency": 9.5,
        "tier": 1,
        "prerequisites": [],
        "topics": {
            "Discrete Mathematics": [
                "Propositional logic",
                "First-order logic",
                "Sets",
                "Relations",
                "Functions",
                "Partial orders",
                "Lattices",
                "Monoids",
                "Groups",
                "Graph connectivity",
                "Matching",
                "Graph colouring",
                "Counting",
                "Recurrence relations",
                "Generating functions",
            ],
            "Linear Algebra": [
                "Matrices",
                "Determinants",
                "Systems of linear equations",
                "Eigenvalues",
                "Eigenvectors",
                "LU decomposition",
            ],
            "Calculus": [
                "Limits",
                "Continuity",
                "Differentiability",
                "Maxima and minima",
                "Mean value theorem",
                "Integration",
            ],
            "Probability and Statistics": [
                "Random variables",
                "Uniform distribution",
                "Normal distribution",
                "Exponential distribution",
                "Poisson distribution",
                "Binomial distribution",
                "Mean",
                "Median",
                "Mode",
                "Standard deviation",
                "Conditional probability",
                "Bayes' theorem",
            ],
        },
    },
    "Digital Logic": {
        "section_number": 2,
        "historical_weight": 5.0,
        "historical_frequency": 6.0,
        "tier": 3,
        "prerequisites": [],
        "topics": {
            "Boolean Algebra and Minimization": [
                "Boolean algebra",
                "Boolean minimization",
                "Algebraic minimization",
                "Karnaugh maps",
                "Tabular method",
            ],
            "Digital Circuits": [
                "Combinational circuit design",
                "Sequential circuit design",
            ],
            "Number Representation and Arithmetic": [
                "Number representation",
                "Fixed-point representation",
                "Floating-point representation",
                "Arithmetic operations",
            ],
        },
    },
    "Computer Organization and Architecture": {
        "section_number": 3,
        "historical_weight": 9.4,
        "historical_frequency": 9.0,
        "tier": 1,
        "prerequisites": ["Digital Logic"],
        "topics": {
            "Instructions and Control Unit": [
                "Instruction sets",
                "Addressing modes",
                "Arithmetic and Logic Unit (ALU)",
                "Hardwired control unit",
                "Microprogrammed control unit",
            ],
            "Memory Organization": [
                "Memory interfacing",
                "Memory hierarchy",
                "Memory performance",
                "Cache memory mapping",
            ],
            "I/O and Pipelining": [
                "I/O interface",
                "Interrupts",
                "DMA",
                "Instruction pipelining",
                "Pipeline hazards",
            ],
        },
    },
    "Programming and Data Structures": {
        "section_number": 4,
        "historical_weight": 9.8,
        "historical_frequency": 9.5,
        "tier": 1,
        "prerequisites": [],
        "topics": {
            "C Programming": [
                "Programming in C",
                "Recursion",
            ],
            "Linear Data Structures": [
                "Arrays",
                "Stacks",
                "Queues",
                "Linked lists",
            ],
            "Non-Linear Data Structures": [
                "Trees",
                "Binary Search Trees",
                "Binary heaps",
                "Graphs",
            ],
        },
    },
    "Algorithms": {
        "section_number": 5,
        "historical_weight": 8.0,
        "historical_frequency": 8.8,
        "tier": 1,
        "prerequisites": ["Programming and Data Structures", "Engineering Mathematics"],
        "topics": {
            "Searching, Sorting, and Hashing": [
                "Searching",
                "Sorting",
                "Hashing",
            ],
            "Asymptotic Complexity": [
                "Asymptotic worst-case time complexity",
                "Asymptotic worst-case space complexity",
            ],
            "Algorithm Design Techniques": [
                "Greedy algorithms",
                "Dynamic programming",
                "Divide and conquer",
            ],
            "Graph Algorithms": [
                "Graph traversals",
                "Minimum spanning trees",
                "Shortest paths",
            ],
        },
    },
    "Theory of Computation": {
        "section_number": 6,
        "historical_weight": 8.0,
        "historical_frequency": 8.5,
        "tier": 2,
        "prerequisites": ["Engineering Mathematics"],
        "topics": {
            "Regular Languages": [
                "Regular expressions",
                "Finite automata",
                "Regular languages",
                "Pumping lemma",
            ],
            "Context-Free Languages": [
                "Context-free grammars",
                "Push-down automata",
                "Context-free languages",
            ],
            "Computability and Undecidability": [
                "Turing machines",
                "Undecidability",
            ],
        },
    },
    "Compiler Design": {
        "section_number": 7,
        "historical_weight": 5.5,
        "historical_frequency": 6.5,
        "tier": 3,
        "prerequisites": ["Theory of Computation"],
        "topics": {
            "Front-End Analysis": [
                "Lexical analysis",
                "Parsing",
                "Syntax-directed translation",
            ],
            "Runtime and Intermediate Code": [
                "Runtime environments",
                "Intermediate code generation",
            ],
            "Code Optimization and Data Flow": [
                "Local optimisation",
                "Data flow analysis",
                "Constant propagation",
                "Liveness analysis",
                "Common subexpression elimination",
            ],
        },
    },
    "Operating Systems": {
        "section_number": 8,
        "historical_weight": 8.8,
        "historical_frequency": 9.0,
        "tier": 1,
        "prerequisites": ["Computer Organization and Architecture", "Programming and Data Structures"],
        "topics": {
            "Processes and Scheduling": [
                "System calls",
                "Processes",
                "Threads",
                "Inter-process communication",
                "CPU scheduling",
                "I/O scheduling",
            ],
            "Synchronization and Deadlocks": [
                "Concurrency",
                "Synchronization",
                "Deadlocks",
            ],
            "Memory and Storage": [
                "Memory management",
                "Virtual memory",
                "File systems",
            ],
        },
    },
    "Databases": {
        "section_number": 9,
        "historical_weight": 7.3,
        "historical_frequency": 8.0,
        "tier": 2,
        "prerequisites": ["Engineering Mathematics", "Programming and Data Structures"],
        "topics": {
            "Data Modeling and Querying": [
                "ER model",
                "Relational model",
                "Relational algebra",
                "Tuple calculus",
                "SQL",
            ],
            "Database Design": [
                "Integrity constraints",
                "Normal forms",
            ],
            "Storage and Indexing": [
                "File organization",
                "Indexing",
                "B-trees",
                "B+ trees",
            ],
            "Transactions": [
                "Transactions",
                "Concurrency control",
            ],
        },
    },
    "Computer Networks": {
        "section_number": 10,
        "historical_weight": 8.3,
        "historical_frequency": 8.5,
        "tier": 2,
        "prerequisites": [],
        "topics": {
            "Layering and Switching": [
                "Principles of layering",
                "Circuit switching",
                "Packet switching",
                "Virtual circuit switching",
                "Network performance metrics",
            ],
            "Data Link Layer": [
                "Error detection",
                "Medium Access Control",
                "Ethernet",
            ],
            "Network Layer and Routing": [
                "Distance vector routing",
                "Link state routing",
                "IPv4",
                "IP fragmentation",
                "CIDR notation",
                "Network Address Translation",
            ],
            "Transport and Application Layers": [
                "TCP",
                "TCP flow control",
                "TCP congestion control",
                "Socket API",
                "DNS",
                "HTTP",
            ],
        },
    },
    "General Aptitude": {
        "section_number": 0,  # Separate subject, contributes 15 marks
        "historical_weight": 15.0,
        "historical_frequency": 10.0,
        "tier": 0,
        "prerequisites": [],
        "topics": {
            "Verbal Aptitude": [
                "English grammar",
                "Vocabulary",
                "Reading comprehension",
                "Sentence completion",
                "Narrative sequencing",
            ],
            "Quantitative Aptitude": [
                "Ratios",
                "Percentages",
                "Powers",
                "Exponents",
                "Logarithms",
                "Permutations",
                "Combinations",
                "Series",
                "Mensuration",
                "Geometry",
                "Elementary statistics",
                "Probability",
                "Data interpretation",
            ],
            "Analytical Aptitude": [
                "Deduction",
                "Induction",
                "Analogy",
                "Numerical relations",
                "Logical reasoning",
            ],
            "Spatial Aptitude": [
                "Translation",
                "Rotation",
                "Scaling",
                "Mirroring",
                "Assembling",
                "Grouping",
                "Paper folding",
                "Paper cutting",
                "2D patterns",
                "3D patterns",
            ],
        },
    },
}


def get_all_subtopics(include_ga: bool = True) -> list[dict[str, str]]:
    """Return a flat list of every official syllabus (subject, topic, subtopic) record."""
    records: list[dict[str, str]] = []
    for subject, meta in GATE_SYLLABUS.items():
        if not include_ga and subject == GENERAL_APTITUDE_SUBJECT:
            continue
        for topic, subtopics in meta["topics"].items():
            for subtopic in subtopics:
                records.append({
                    "subject": subject,
                    "topic": topic,
                    "subtopic": subtopic,
                })
    return records


def build_initial_syllabus_db() -> dict[str, dict[str, Any]]:
    """Initialize structured syllabus database keyed by 'Subject::Topic::Subtopic'."""
    db: dict[str, dict[str, Any]] = {}
    for rec in get_all_subtopics(include_ga=True):
        key = f"{rec['subject']}::{rec['topic']}::{rec['subtopic']}"
        db[key] = {
            "subject": rec["subject"],
            "topic": rec["topic"],
            "subtopic": rec["subtopic"],
            "concepts_covered": [],
            "highest_difficulty": "foundation",
            "completion_status": "not_started",  # not_started | in_progress | completed
            "questions_attempted": 0,
            "correct": 0,
            "accuracy": None,
            "revision_status": "none",  # none | scheduled | due | revised
            "last_practiced_day": None,
            "next_review_day": None,
        }
    return db


def is_valid_syllabus_mapping(subject: str, topic: str, subtopic: str | None = None) -> bool:
    """Verify that (subject, topic, subtopic) exists in the official GATE 2027 syllabus."""
    if subject not in GATE_SYLLABUS:
        return False
    topics = GATE_SYLLABUS[subject]["topics"]
    if topic not in topics:
        return False
    if subtopic is not None and subtopic not in topics[topic]:
        return False
    return True
