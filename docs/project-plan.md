# ExamArchitect — Intelligent University Examination Scheduling System

**Academic title:** Automated University Examination Timetable Generation and Resource Optimization Using Graph Coloring and Constraint-Based Backtracking  
**Team:** Three students  
**Proposed duration:** Six weeks  
**Domain:** Design and Analysis of Algorithms, combinatorial optimization, software engineering and university administration  
**Status:** Proposed specification; not yet implemented or benchmarked.

## 1. Project vision

Build a complete examination planning and decision-support platform, rather than a program that merely assigns colors to graph vertices. The system imports student registrations, detects conflicts, schedules examinations, allocates rooms and invigilators, generates seating plans, validates results, supports approval and publication, and repairs schedules when disruptions occur.

The system answers what examinations are required, when they should occur, where students should sit, who should invigilate, how fair and efficient the schedule is, and what happens when circumstances change.

```mermaid
flowchart TD
 A[University data] --> B[Weighted conflict graph]
 B --> C[Graph coloring and constraint-based backtracking]
 C --> D[Room, seating and faculty allocation]
 D --> E[Optimization and independent validation]
 E --> F[Approval and publication]
 D -->|Resource infeasibility| C
 F --> G[Disruption management]
 G --> C
```

## 2. Scope and engineering verticals

| Vertical | Responsibilities |
|---|---|
| Scheduling intelligence | Conflict detection, graph coloring, backtracking, constraint satisfaction, optimization and benchmarking |
| Resource management | Rooms, seating, faculty matching, persistence, APIs and disruption handling |
| Administration and analytics | Full-stack interface, visualizations, policy configuration, publication and reporting |

The recommended submission includes the mandatory foundation and differentiating features described in Section 19. Advanced extensions are optional.

## 3. Functional modules

### 3.1 University data management

| Entity | Data |
|---|---|
| University and examination session | Academic year, dates, policies |
| Department and programme | Department code, degree, semester |
| Student | Enrollment ID, programme, semester, accommodation requirements |
| Subject | Code, name, credits, duration |
| Registration | Student-subject-session relationship, regular/backlog status |
| Faculty | Department, availability, workload limits |
| Room | Building, capacity, layout, accessibility |
| Slot | Date, start time, end time |
| Policy | Holidays, restrictions, preferences and weights |

Support CSV/Excel imports, duplicate detection, referential validation, elective and interdisciplinary courses, backlog/reappear examinations, multiple departments and semesters, configurable holidays, and seeded synthetic data generation. Report invalid rows with actionable errors. A fifth-semester student appearing for a third-semester backlog paper must be protected from conflicts across both semesters.

### 3.2 Conflict detection

Construct a weighted undirected graph G=(V,E), with one vertex per examination and an edge whenever two examinations share a registered student. For student sets S_i and S_j, the edge weight is w_ij = |S_i ∩ S_j|. Adjacent vertices cannot occupy overlapping examination intervals.

Build edges by enumerating unordered pairs of registered subjects for each student, deduplicating registrations first. Complexity is O(sum_s k_s²), where k_s is the number of subjects registered by student s. Sparse adjacency lists are preferred; generate matrices on demand.

Outputs: adjacency lists, weighted matrix, graph visualization, degree and density statistics, common-student counts, connected components and high-conflict subject rankings.

Illustrative graph (synthetic, not actual university data):

```mermaid
graph LR
 DAA ---|42| CN
 DAA ---|38| OS
 CN ---|45| OS
 CN ---|24| SE
 OS ---|36| SE
 DAA ---|31| CD
 OS ---|28| CD
 SE ---|19| CD
```

One valid coloring of this example is slot 1: DAA and SE; slot 2: CN and CD; slot 3: OS. A color is an abstract slot, not necessarily a date until mapped to the actual calendar.

### 3.3 Multi-algorithm scheduling engine

| Algorithm | Purpose | Complexity / qualification |
|---|---|---|
| Greedy coloring | Baseline | O(V+E) with efficient color marking |
| Welsh-Powell | Descending-degree ordering | O(V²) typical implementation |
| DSATUR | Prioritize saturation degree | O(V²) with suitable incremental bookkeeping |
| Backtracking | Search feasible assignments | O(K^V) worst case, K candidate slots |
| Forward checking | Remove impossible future assignments | Implementation-dependent |
| Branch and bound | Improve incumbent solutions | Exponential worst case |
| Simulated annealing | Optional soft-constraint improvement | Depends on iterations and move evaluation |

Primary approach: DSATUR ordering plus constraint-based backtracking and local optimization. Use minimum remaining values, degree tie-breaking, least constraining values, forward checking, reversible domain updates, constraint propagation, deterministic tie-breaking, time limits and lower/upper bounds. A clique provides a lower bound on abstract colors; a valid coloring provides an upper bound for the unconstrained coloring problem, not necessarily the full resource-constrained problem.

```text
validate input and build conflict graph
construct permitted slot domains
estimate graph-coloring lower bound
try DSATUR-based initial assignment
search with MRV/DSATUR ordering and forward checking
    reject hard-constraint violations
    check resource feasibility and backtrack when necessary
    retain best independently validated incumbent
improve feasible incumbent with local moves or branch and bound
return schedule, metrics, explanations and search status
```

Return distinct statuses: OPTIMAL (only with proof), FEASIBLE, INFEASIBLE (only with proof), TIMEOUT_NO_SOLUTION, and INVALID_INPUT. A time-limited run with a valid incumbent returns FEASIBLE with a timeout indicator. Never treat a failed heuristic as proof of infeasibility.

## 4. Constraint management

### Hard constraints

| ID | Rule |
|---|---|
| H01 | No overlapping examinations for any student |
| H02 | Every required examination scheduled exactly once |
| H03 | Room capacity not exceeded |
| H04 | No incompatible room bookings or overlapping allocations |
| H05 | No faculty double-booking |
| H06 | Examinations within permitted dates |
| H07 | No examinations on holidays |
| H08 | Examination duration fits slot |
| H09 | Rooms and faculty available |
| H10 | Required accessibility arrangements satisfied |
| H11 | Locked examinations remain fixed |
| H12 | Minimum required invigilators assigned |
| H13 | Every registered student assigned exactly one valid seat per examination |

### Soft constraints

| ID | Objective | Suggested priority |
|---|---|---|
| S01 | Avoid multiple exams per student per day | Very high |
| S02 | Avoid consecutive examination days | High |
| S03 | Preparation gaps before difficult subjects, if difficulty data is supplied | High |
| S04 | Minimize examination period | Medium |
| S05 | Balance faculty workload | Medium |
| S06 | Improve room utilization | Medium |
| S07 | Reduce building changes | Low |
| S08 | Distribute student workload evenly | High |
| S09 | Minimize changes to published timetables | Very high |

Minimize F(T) = sum_i w_i P_i(T), where penalties P_i are normalized to comparable scales and weights are configurable. Hard constraints are never traded for soft improvements. Example policy weights: preparation gaps 40%, examination period 25%, room utilization 15%, faculty workload 10%, schedule stability 10%. These are proposed defaults, not university policy. Define normalization and report individual penalties alongside the aggregate score.

## 5. Room allocation engine

Implement First Fit Decreasing, Best Fit Decreasing, capacity-aware splitting and bounded backtracking. Standard bin packing assumes indivisible items; examination splitting requires explicit adaptations. Support large exams across multiple rooms, mixed-subject rooms where permitted, accessible seating, building preferences, room outages and effective exam seating capacity.

Illustrative slot: CN 120 students, OS 85, Economics 45.

| Room | Capacity | Allocation |
|---|---:|---|
| 101 | 100 | CN 100 |
| 102 | 80 | OS 80 |
| 103 | 60 | Economics 45, OS 5 |
| 104 | 40 | CN 20 |
| 105 | 30 | Unused |

250 students seated; four rooms used; used-room occupancy = 250/280 = 89.3%. This example assumes mixed-subject rooms are permitted. If resources cannot accommodate a slot, feed the failure back into scheduling rather than publishing an invalid result.

## 6. Seating arrangement generator

Generate roll-number-wise individual assignments using configurable room layouts, blocked seats, accessible seats and alternating subjects where feasible. Minimize adjacent same-subject seating as a soft objective unless explicitly mandated. Produce room-wise attendance sheets and printable plans. Validate unique seats, complete student coverage and capacity.

Example layout (illustrative):

```text
                 INVIGILATOR DESK
 CN-001   OS-001   CN-002   OS-002
 OS-003   CN-003   OS-004   CN-004
 CN-005   OS-005   CN-006   OS-006
```

## 7. Faculty and invigilator allocation

Represent eligible faculty-duty pairs as a bipartite graph. Use matching for individual slots; enforce daily workload and overlapping duty restrictions across the complete schedule. Consider availability, leave, department preferences, required invigilator counts and workload fairness. Advanced extension: min-cost max-flow with appropriate faculty/day/slot capacity nodes to minimize undesirable assignments and balance workloads. Report unmatched duties and feed resource failures back into scheduling.

## 8. Dynamic rescheduling and disruption management

| Disruption | Response |
|---|---|
| Unexpected holiday | Move affected examinations |
| Room unavailable | Reallocate students, then reschedule if necessary |
| Faculty leave | Find eligible replacement |
| Examination postponed | Identify feasible alternative slots |
| Late backlog registration | Detect new conflicts and repair |
| Duration change | Revalidate affected intervals |
| Manual edit | Show downstream consequences |

Minimize D(T,T') = sum_v 1[T(v) != T'(v)] for examination slot changes, optionally adding separate room and faculty change penalties. Preserve locked and unaffected assignments where feasible; progressively expand the repair neighborhood if needed. Rank alternatives by feasibility, student impact, resource impact and stability. Show before/after differences and require approval before publishing a revised version.

Example: Monday DAA, Tuesday CN, Wednesday OS, Thursday SE. If Wednesday becomes unavailable and Friday is feasible, move only OS to Friday. One of four exams moves; 75% preserved; validate all constraints again.

## 9. Explainability and infeasibility analysis

Provide traceable reasons for rejected slots, selected assignments and resource decisions. Examples: two exams share 42 students; an earlier slot conflicts with a locked exam; available rooms cannot accommodate enrollment; a faculty member is unavailable. Report proven bottlenecks such as a clique larger than the available number of non-overlapping slots. Distinguish necessary conditions from sufficient proofs. Recommend adding slots or rooms, adjusting availability, or relaxing soft preferences; never silently relax hard constraints. Do not invent explanations that are not supported by recorded decisions.

## 10. Algorithm benchmarking laboratory

Compare algorithms on identical datasets, policies, hardware and time budgets. Separate pure graph-coloring benchmarks from full constrained scheduling benchmarks so results are comparable. Record runtime, peak memory, slots used, hard violations, normalized penalties, backtracks, explored nodes, known bounds, optimality gap where valid, and scalability. Repeat randomized runs with fixed seeds and report median and variability.

| Dataset | Students | Subjects | Rooms |
|---|---:|---:|---:|
| Micro | 50 | 10 | 3 |
| Small | 250 | 25 | 8 |
| Department | 1,000 | 60 | 15 |
| College | 5,000 | 200 | 50 |
| University | 20,000 | 600 | 150 |

Generate sparse, dense, backlog-heavy, resource-constrained and deliberately infeasible cases. These are proposed test targets, not measured capabilities. Produce runtime, slot count, penalty, density and scalability charts using actual measured results. Optional: use public examination timetabling benchmarks with documented format and policy differences.

## 11. Roles and lifecycle

| Capability | Administrator | Faculty | Student |
|---|:---:|:---:|:---:|
| Manage data, policies and imports | Yes | No | No |
| Generate, compare, approve and publish | Yes | No | No |
| Submit faculty availability | Yes | Own | No |
| View invigilation duties | Yes | Own | No |
| View personal timetable and seating | Yes | Relevant | Own |
| Download reports | All authorized | Relevant | Own |

Lifecycle: Draft → Generated → Validated → Approved → Published → Archived. Published versions are immutable; changes create a new draft with a version history and audit trail. Validate server-side permissions for every operation.

## 12. User interface

Design a professional university administration SaaS-style interface with accessible typography, responsive layouts, clear tables and useful charts.

| Page | Function |
|---|---|
| Overview | Student, subject, conflict and occupancy KPIs; daily workload |
| University data | CRUD, imports, validation errors |
| Conflict explorer | Interactive weighted graph and matrix |
| Scheduling studio | Algorithm, policy and time-limit configuration; progress |
| Timetable calendar | Department, semester, subject filters; validated manual edits |
| Resource manager | Rooms, capacities and availability |
| Seating planner | Room layouts and printable assignments |
| Faculty portal | Availability and duties |
| Student portal | Personal examination timetable and seating |
| Algorithm laboratory | Comparable measured performance charts |
| Disruption centre | What-if scenarios and repair alternatives |
| Reports centre | PDF, Excel and CSV exports |
| Audit history | Versions, approvals and changes |

## 13. Technology stack

| Layer | Proposed technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS, shadcn/ui |
| Backend | Python, FastAPI |
| Database | PostgreSQL, SQLAlchemy, Alembic |
| Validation | Pydantic |
| Graph visualization | Cytoscape.js |
| Analytics | Recharts |
| Calendar | FullCalendar |
| Data processing | Pandas |
| Independent graph verification | NetworkX |
| Reports | OpenPyXL, ReportLab |
| Testing | Pytest, Vitest, Playwright |
| Deployment | Docker Compose |
| Version control and CI | GitHub, GitHub Actions |

Implement core algorithms ourselves. NetworkX or OR-Tools may be used as independent verification or benchmark references, not as replacements for the primary academic contribution.

## 14. System architecture

Use a modular monolith with a pure, independently testable algorithm engine. Avoid unnecessary microservices. Long-running scheduling jobs should execute outside the HTTP request lifecycle, with progress, cancellation and bounded execution. Persist input snapshots, configuration, seed, status and results.

```mermaid
flowchart TD
 UI[React portals and dashboards] --> API[FastAPI REST API and authentication]
 API --> JOB[Scheduling job manager]
 API --> DB[(PostgreSQL)]
 JOB --> ENGINE[Domain and algorithm engine]
 ENGINE --> G[Conflict graph and coloring]
 ENGINE --> S[Backtracking and optimization]
 ENGINE --> R[Room, seating and faculty allocation]
 ENGINE --> V[Independent validation and explanations]
 ENGINE --> B[Benchmarking and rescheduling]
 JOB --> DB
 API --> REP[PDF, Excel and CSV reports]
```

Suggested API groups: `/students`, `/subjects`, `/registrations`, `/rooms`, `/faculty`, `/sessions`, `/policies`, `/conflicts`, `/generation-runs`, `/timetables`, `/benchmarks`, `/disruptions`, `/reports`. Generation returns a job ID; status and results are retrieved separately. Publishing requires a validated version and authorization.

## 15. Database design

Approximately 24 core tables, subject to normalization and implementation review.

| Domain | Tables |
|---|---|
| Authentication | users, roles |
| Academic structure | departments, programmes, semesters |
| Academic records | students, subjects, registrations |
| Infrastructure | buildings, rooms, room_availability |
| Faculty | faculty, faculty_availability |
| Examination planning | exam_sessions, exam_slots, scheduling_policies |
| Scheduling | timetable_versions, exam_assignments |
| Resources | room_allocations, seat_assignments, invigilation_duties |
| Monitoring | generation_runs, benchmark_results, audit_logs |

```mermaid
erDiagram
 STUDENT ||--o{ REGISTRATION : registers
 SUBJECT ||--o{ REGISTRATION : includes
 EXAM_SESSION ||--o{ REGISTRATION : scopes
 EXAM_SESSION ||--o{ EXAM_SLOT : contains
 EXAM_SESSION ||--o{ TIMETABLE_VERSION : versions
 TIMETABLE_VERSION ||--o{ EXAM_ASSIGNMENT : contains
 SUBJECT ||--o{ EXAM_ASSIGNMENT : scheduled
 EXAM_SLOT ||--o{ EXAM_ASSIGNMENT : hosts
 EXAM_ASSIGNMENT ||--o{ ROOM_ALLOCATION : uses
 ROOM ||--o{ ROOM_ALLOCATION : provides
 ROOM_ALLOCATION ||--o{ SEAT_ASSIGNMENT : contains
 STUDENT ||--o{ SEAT_ASSIGNMENT : receives
 ROOM_ALLOCATION ||--o{ INVIGILATION_DUTY : requires
 FACULTY ||--o{ INVIGILATION_DUTY : performs
```

Use primary and foreign keys, unique student-subject-session registrations, unique subject assignments per timetable version, transactional publication, and indexes on enrollment and scheduling relationships. Shared rooms require duty records to avoid duplicate staffing; refine the conceptual schema accordingly. Keep sensitive student data restricted and use synthetic records for demonstrations.

## 16. Repository structure

```text
examarchitect/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── auth/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── repositories/
│   │   ├── services/
│   │   └── main.py
│   ├── engine/
│   │   ├── conflicts/
│   │   │   ├── graph_builder.py
│   │   │   └── conflict_analyzer.py
│   │   ├── coloring/
│   │   │   ├── greedy.py
│   │   │   ├── welsh_powell.py
│   │   │   └── dsatur.py
│   │   ├── scheduling/
│   │   │   ├── backtracking.py
│   │   │   ├── heuristics.py
│   │   │   ├── constraints.py
│   │   │   └── optimizer.py
│   │   ├── allocation/
│   │   │   ├── rooms.py
│   │   │   ├── seating.py
│   │   │   └── invigilators.py
│   │   ├── rescheduling/
│   │   ├── validation/
│   │   ├── benchmarking/
│   │   └── explanations/
│   ├── reports/
│   ├── migrations/
│   └── tests/
├── frontend/src/
│   ├── components/
│   ├── pages/
│   ├── features/
│   ├── hooks/
│   ├── services/
│   └── types/
├── frontend/tests/
├── datasets/
│   ├── samples/
│   ├── benchmarks/
│   └── generator/
├── docs/
│   ├── SRS.md
│   ├── architecture.md
│   ├── algorithms.md
│   ├── API.md
│   └── user_manual.md
├── docker-compose.yml
├── .github/workflows/
└── README.md
```

## 17. Team division

### Student 1 — Algorithm engineering

Conflict graph construction, greedy/Welsh-Powell/DSATUR, backtracking, constraint propagation, optimization, correctness arguments, complexity analysis and benchmarking. Viva focus: graph theory, NP-hardness, heuristics and search pruning.

### Student 2 — Backend and resource optimization

Database, REST APIs, authentication, room allocation, seating, faculty matching, rescheduling and reporting. Viva focus: bin packing, bipartite matching, database normalization and resource optimization.

### Student 3 — Frontend and system analytics

Dashboards, conflict graphs, calendar editor, policy configuration, portals, benchmarking visualizations, integration and end-to-end tests. Viva focus: system design, data visualization, state management and explainability.

All students should understand the complete system and contribute to integration, testing and documentation. Record actual contributions accurately.

## 18. Six-week development roadmap

| Week | Algorithms | Backend/resources | Frontend/integration | Exit criterion |
|---|---|---|---|---|
| 1 | Formal model, graph design | Schema, imports | Wireframes, project skeleton | Requirements and dataset ready |
| 2 | Graph and baseline coloring | APIs and persistence | Data pages, conflict explorer | Baseline schedule generated |
| 3 | Backtracking, constraints | Room allocation | Scheduling studio and calendar | Resource-aware valid schedule |
| 4 | Optimization and validation | Seating, faculty allocation | Portals and resource pages | End-to-end generation |
| 5 | Benchmarks and search improvements | Rescheduling and versions | Analytics and disruption centre | Differentiators integrated |
| 6 | Stress tests and measured results | Reports, deployment | E2E tests and demo polish | Submission-ready release |

## 19. Feature prioritization

### Tier 1 — Mandatory foundation

- [ ] University data and enrollment management
- [ ] Weighted conflict graph
- [ ] Greedy, Welsh-Powell and DSATUR
- [ ] Constraint-based backtracking
- [ ] Hard and soft constraint validation
- [ ] Room allocation
- [ ] Timetable interface and exports
- [ ] Automated testing

### Tier 2 — Project differentiators

- [ ] Dynamic rescheduling
- [ ] Faculty allocation
- [ ] Seating arrangement generation
- [ ] Algorithm benchmarking dashboard
- [ ] Explainable scheduling
- [ ] Configurable optimization priorities
- [ ] Version history and approval workflow

### Tier 3 — Advanced extensions

- [ ] Simulated annealing optimization
- [ ] Min-cost max-flow faculty allocation
- [ ] Exact optimization on small datasets
- [ ] Multi-campus examination scheduling
- [ ] Advanced fairness analytics
- [ ] International benchmark dataset support

Complete Tiers 1 and 2 before attempting Tier 3. Protect the hybrid scheduler, resource allocation, rescheduling, explainability and benchmarking from unnecessary scope reductions.

## 20. Testing and quality assurance

Target approximately 300–500 meaningful automated cases, not a test count for its own sake.

| Category | Proposed cases |
|---|---:|
| Conflict detection | 30–50 |
| Coloring | 40–60 |
| Constraints and backtracking | 60–80 |
| Room and seating allocation | 40–60 |
| Faculty assignment | 20–30 |
| Rescheduling | 25–40 |
| API and database | 40–60 |
| Frontend and integration | 25–40 |
| Edge cases and stress | 20–40 |

Critical cases: empty datasets, isolated vertices, complete graphs, disconnected graphs, duplicate registrations, backlog conflicts, insufficient capacity, inaccessible rooms, faculty shortages, overlapping intervals, locked conflicts, timeouts, late registrations and failed manual edits. Use brute-force reference solutions for small instances, property-based invariants where appropriate, and independent validation of all generated schedules.

| Non-functional requirement | Acceptance target |
|---|---|
| Correctness | Zero hard violations in published schedules |
| Reproducibility | Recorded inputs, seeds and configuration |
| Reliability | Graceful invalid input, infeasibility and timeout handling |
| Security | Role-based authorization and secure password hashing |
| Privacy | Restricted student data access |
| Maintainability | Typed, modular, documented code |
| Scalability | Measured on progressively larger datasets |
| Usability | Bulk imports and actionable errors |
| Auditability | Immutable published versions and change logs |

## 21. Academic submission deliverables

| Deliverable | Contents |
|---|---|
| Working application | Full-stack system and demo data |
| GitHub repository | Source, genuine commit history, setup instructions |
| Synopsis | Problem, objectives, methodology |
| SRS | Functional and non-functional requirements |
| Design document | UML, ER diagrams, architecture |
| Algorithm documentation | Pseudocode, correctness and complexity |
| Experimental report | Datasets, actual measured results and Python-generated charts |
| Testing report | Cases, coverage and results |
| User manual | Administrator, faculty and student workflows |
| Presentation | Problem, methodology, results and demonstration |
| Sample datasets | Reproducible scenarios |
| Deployment package | Docker-based local setup |
| Viva preparation | Individual and system-level questions |

## 22. Final demonstration strategy

1. Import a synthetic college dataset with electives and backlog registrations.
2. Reveal the weighted conflict graph and inspect shared-student conflicts.
3. Compare Greedy, Welsh-Powell and DSATUR on the same dataset.
4. Generate a constraint-aware optimized timetable.
5. Allocate rooms, seats and invigilators.
6. Simulate a holiday or room outage and repair the schedule.
7. Show independent validation, zero hard violations and quality metrics.
8. Approve, publish and export the date sheet, personalized schedules and administrative reports.

Target demonstration duration: 10–15 minutes. Prepare a smaller deterministic dataset as a fallback for live demonstrations.

## 23. Academic relevance

| Subject | Application |
|---|---|
| DAA | Graph coloring, backtracking, pruning, matching |
| Discrete mathematics | Graph theory and combinatorics |
| Operations research | Resource allocation and multi-objective optimization |
| DBMS | Relational design, normalization and transactions |
| Software engineering | Requirements, architecture and testing |
| Operating systems | Background jobs, concurrency and resource management |
| Web development | REST APIs and full-stack interfaces |
| Data analytics | Experimental evaluation and decision metrics |
| Information security | Authentication, authorization and auditability |

Graph coloring solves the mathematical abstraction; ExamArchitect addresses the institutional problem that produced it.

## 24. Final specification and implementation decisions

The intended submission is a small-scale examination administration platform with 12+ functional modules, 10+ algorithmic techniques, approximately 24 database entities, 13 application pages and a target of 300–500 automated tests. These counts are planning estimates, not completed work.

**Core contribution:** A hybrid constraint-aware scheduling engine integrating graph coloring, backtracking, resource optimization, explainable decisions and minimum-disruption rescheduling.

Do not add LLMs, blockchain or unrelated technologies merely to increase apparent complexity. Prioritize robust algorithms, independent verification, defensible experimental results and a polished interface.

### Assumptions, limitations and next steps

- The six-week timeline, technology stack, policy defaults, synthetic dataset sizes and priorities are proposed decisions, not confirmed university requirements.
- The submission deadline, institutional examination rules, actual enrollment data and deployment restrictions have not been supplied.
- All examples are illustrative. No application has been implemented, tested or benchmarked as part of this plan.
- Exact optimization is not expected to scale indefinitely; use bounded search and clearly report guarantees and limitations.
- Mixed-subject rooms and accessibility policies must be confirmed before real deployment.
- Next: freeze requirements, formalize interval and resource constraints, define engine interfaces and data contracts, finalize the schema, then implement the baseline graph engine and independent validator.
