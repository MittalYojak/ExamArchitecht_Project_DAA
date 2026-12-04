# System design

```mermaid
flowchart TD
 A["University portals"] --> B["FastAPI and role checks"]
 B --> C["Drafts and version store"]
 B --> D["Job queue"]
 D --> E["Calendar search"]
 E --> F["Rooms, seats and duties"]
 F --> G["Independent audit"]
 G --> C
 C --> H["Approval and publication"]
 H --> I["Personal queries and reports"]
```

## Modules

| Module | Responsibility |
|---|---|
| domain, samples, exchange | Strict scenario contract, deterministic generation, spreadsheet round trips |
| graph | Sparse weighted adjacency, connected components, clique witness and three colourings |
| scheduling, resources | Calendar domains, bounded optimisation, packing and matching |
| audit, repair | Independent reconstruction, metrics and phased neighbourhood search |
| storage, jobs | Parameterized SQL, transaction boundaries, password verification, queue and cancellation |
| main | Role-scoped API and static frontend |
| web | User input, job polling, date sheet, room rendering, staff/student portals |
| experiments, tests | Deterministic comparisons and correctness evidence |

## Persistent relationships

```mermaid
erDiagram
 USERS ||--o{ TOKENS : authenticates
 RUNS ||--o{ RUNS : revises
 RUNS ||--o{ ASSIGNMENTS : schedules
 ASSIGNMENTS ||--o{ SEATS : seats
 RUNS ||--o{ DUTIES : staffs
```

Drafts hold editable scenarios by session. Each run records its own immutable input and policy, method, time allowance and structured result. Scenarios embed a student/subject registration relation, slots, room layout, faculty and calendar policy. Published allocations additionally have relational keys on version, exam and student. One physical seat can occur once in a room and slot within a version. A shared room creates one set of required duties for all its subjects. Personal queries have indexes on version and identity.

Lifecycle transitions are serialized with an immediate write transaction in SQLite or a transaction-level advisory lock in PostgreSQL. Publishing checks the current parent, archives the predecessor, changes the new stage and appends audit events in one transaction. A partial unique index enforces at most one published version per session. Generated versions also pass independent validation again before validation, approval and publication, incorporating newly reported faculty leave.

## Trust and reliability

Password verifiers use salted scrypt. Browser sessions use randomly generated tokens; the database stores their hashes. The cookie is HTTP-only and same-site strict. User identity is resolved on the server. Personal APIs accept a session ID and derive the person from the login. Reports use explicit column lists. Spreadsheet exports protect formula-like text values. Snapshot, job and graph endpoints require administrator privileges.

One bounded search worker executes outside HTTP handlers; polling reads persisted progress. The process-local cancellation event is checked throughout the search. Timeout precision depends on cooperative checkpoints and audit time. Bulk personal records, generated passwords and local databases are excluded from repository tracking.
