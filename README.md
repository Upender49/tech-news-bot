# 🎯 GATE 2027 CSE Personal Teacher Bot

An automated **GATE 2027 Computer Science & Information Technology (CSE)** personal preparation teacher running on Telegram every **3 hours** via GitHub Actions — zero external dependencies (Python stdlib only).

> **Note:** This system is engineered as a rigorous 60–90 day preparation teacher to maximize syllabus coverage, problem-solving ability, and exam readiness. Following a bot alone does not guarantee GATE qualification — pair it with active self-solving, full-length timed mock tests, and standard textbooks.

---

## 📚 Official GATE 2027 CSE Syllabus Coverage

Follows the exact official **10 CS Sections** plus **General Aptitude** tracked as a separate subject:

| Section | Subject | Topics Covered |
|---|---|---|
| Section 1 | **Engineering Mathematics** | Discrete Mathematics (Logic, Sets, Relations, Functions, Partial Orders, Lattices, Monoids, Groups, Graphs, Counting, Recurrences, Generating Functions), Linear Algebra, Calculus, Probability & Statistics |
| Section 2 | **Digital Logic** | Boolean algebra, Combinational & sequential circuits, Minimization, Number representations & computer arithmetic (fixed & floating point) |
| Section 3 | **Computer Organization and Architecture** | Machine instructions & addressing modes, ALU, data-path & control unit, Instruction pipelining & hazards, Memory hierarchy (cache, main, secondary), I/O interface (interrupt & DMA) |
| Section 4 | **Programming and Data Structures** | Programming in C, Recursion, Arrays, Stacks, Queues, Linked lists, Trees, Binary search trees, Binary heaps, Graphs |
| Section 5 | **Algorithms** | Searching, sorting, hashing, Asymptotic worst-case time & space complexity, Greedy, Dynamic programming, Divide-and-conquer, Graph traversals, MST, Shortest paths |
| Section 6 | **Theory of Computation** | Regular expressions & finite automata, Context-free grammars & push-down automata, Regular & CFL pumping lemma, Turing machines & undecidability |
| Section 7 | **Compiler Design** | Lexical analysis, Parsing, Syntax-directed translation, Runtime environments, Intermediate code generation, Local optimisation, Data flow analyses |
| Section 8 | **Operating Systems** | System calls, processes, threads, IPC, concurrency & synchronization, Deadlock, CPU & I/O scheduling, Memory management & virtual memory, File systems |
| Section 9 | **Databases** | ER-model, Relational model (algebra, tuple calculus, SQL), Integrity constraints, Normal forms, File organization, Indexing (B & B+ trees), Transactions & concurrency control |
| Section 10 | **Computer Networks** | Concept of layering (OSI & TCP/IP), Packet/circuit/VC switching, Data link layer (framing, error detection, MAC, Ethernet), Routing (distance vector, link state), Fragmentation & IPv4/CIDR, IPv4 support protocols (ARP, DHCP, ICMP), NAT, Transport layer (flow/congestion control, UDP, TCP, sockets), Application layer (DNS, SMTP, HTTP, FTP, Email) |
| Separate | **General Aptitude** | Verbal Aptitude, Quantitative Aptitude, Analytical Aptitude, Spatial Aptitude (rotated continuously in every session) |

---

## 🏗️ Modular Architecture

```
Automation/
├── main.py                  # Main orchestrator (BOT_MODE=gate default; optional aptitude fallback)
├── config.py                # Environment variable configuration
├── sender.py                # Telegram Bot API delivery with retry protection (stdlib only)
├── gate_syllabus.py         # Exact GATE 2027 CSE 10-section syllabus + separate General Aptitude
├── gate_resources.py        # Verified educational URLs (NPTEL, MIT OCW, GfG, CP-Algorithms)
├── gate_validator.py        # Question/answer schema validator & exact + semantic duplicate detector
├── gate_formatter.py        # Inline Q&A Telegram HTML formatter + adaptive <=3500 char chunking
├── gate_engine.py           # Priority allocation, 90-day 7-phase roadmap, spaced repetition, weekly revision & mock tests
├── gate_state.json          # Persistent learning state & preserved question history
├── test_gate.py             # Automated verification suite
├── gate_questions/          # Subject-wise validated question bank (MCQ, MSQ, NAT, Verified PYQs)
│   ├── __init__.py
│   ├── discrete_math.py
│   ├── engineering_math.py
│   ├── digital_logic.py
│   ├── coa.py
│   ├── programming_ds.py
│   ├── algorithms.py
│   ├── toc.py
│   ├── compiler_design.py
│   ├── operating_systems.py
│   ├── databases.py
│   ├── computer_networks.py
│   ├── general_aptitude.py
│   └── pyqs.py
└── .github/workflows/
    └── news_bot.yml         # GitHub Actions schedule (0 */3 * * *)
```

---

## ✨ Key Pedagogical Features

- **Mandatory Inline Q&A Format:** Every question is immediately followed by its Options, Correct Answer, Concept, Explanation (or Short Explanation + Verified Learning Resource + Focus Guidance for deep concepts), GATE Trap, and Key Takeaway — never grouped at the bottom.
- **Exact Question Mix:** Sends **10 questions per session** covering **MCQ**, **MSQ**, and **NAT** types, **1–2 General Aptitude** questions (rotating Verbal/Quant/Analytical/Spatial), and **Verified GATE PYQs** clearly distinguished from GATE-style practice questions.
- **90-Day 7-Phase Roadmap:**
  1. Days 1–10: Phase 1 — Foundation
  2. Days 11–35: Phase 2 — Core High-Weightage Subjects
  3. Days 36–50: Phase 3 — Remaining Syllabus Completion
  4. Days 51–60: Phase 4 — Verified PYQ Practice
  5. Days 61–70: Phase 5 — Systematic Revision
  6. Days 71–80: Phase 6 — Advanced & Mixed Practice
  7. Days 81–90: Phase 7 — Full GATE Mock Tests
- **Spaced Repetition & Weekly Revision:** Automatic review schedule (`Day 1 → 3 → 7 → 14 → 30 → 60`), Day-7 Weekly Revision sessions, Weak-Topic tracking, and periodic GATE Mock Test sessions (with GATE negative marking annotations for MCQ and zero negative marking for MSQ/NAT).
- **Exact + Semantic Duplicate Prevention:** Preserves question history across runs and rejects exact hash matches as well as high-similarity rewordings.

---

## ⚙️ Configuration Variables

Configure via GitHub Actions workflow env or repository secrets/variables:

| Variable | Default | Description |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | *(required secret)* | Telegram Bot API token from @BotFather |
| `TELEGRAM_CHAT_ID` | *(required secret)* | Target Telegram chat or group ID |
| `BOT_MODE` | `gate` | `gate` (GATE 2027 CSE Teacher) or `aptitude` |
| `QUESTIONS_PER_SESSION` | `10` | Number of questions sent per 3-hour session |
| `QUIZ_INTERVAL_HOURS` | `3` | Interval between automated sessions |
| `STUDY_PLAN_DAYS` | `90` | Target preparation roadmap duration (60–90 days) |
| `GATE_BRANCH` | `CSE` | GATE examination branch |
| `TIMEZONE` | `Asia/Kolkata` | Timezone for day tracking and scheduling |
| `GA_ENABLED` | `true` | Include General Aptitude in every session |
| `PYQ_ENABLED` | `true` | Include verified GATE PYQs |
| `SPACED_REPETITION` | `true` | Schedule reviews on Days 1, 3, 7, 14, 30, 60 |
| `WEEKLY_REVISION` | `true` | Trigger Weekly Revision every 7th day |
| `ADAPTIVE_DIFFICULTY` | `true` | Adapt question difficulty to roadmap phase |
| `DUPLICATE_DETECTION` | `true` | Enforce exact + semantic deduplication |
| `LEARNING_RESOURCE_LINKS` | `true` | Attach verified external study links for deep topics |
| `MOCK_TEST_ENABLED` | `true` | Enable periodic GATE Mock Test sessions |

---

## 🧪 Local Verification

```bash
python test_gate.py
```

Runs all 4 validation suites:
1. Official GATE 2027 10-section CS syllabus + separate General Aptitude check
2. Question bank schema integrity, MCQ/MSQ/NAT rules, PYQ labeling, and semantic duplicate detection
3. Inline Q&A Telegram formatting, verified learning resources, and `<= 3500` char message chunking
4. Weekly revision, mock test mode, weak-topic prioritization, spaced repetition, and 15-session simulation
