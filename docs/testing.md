# Testing report

Local command: `python -m unittest discover -s tests`. Result: **350 passing test methods** on Python 3.12. The browser smoke is a separate executable. CI defines a Chromium workflow and a PostgreSQL publication test. Check the repository's Actions tab for the result for a given commit.

| Group | Cases | Coverage |
|---|---:|---|
| Colouring invariants | 252 | 84 seeded topologies per method: validity, determinism, clique bound, component coverage |
| Exhaustive reference calendars | 72 | Enumerate every three-slot assignment for three exams; compare feasibility and the optimum same-day-pair count |
| Operational constraints | 21 | Registration weights and validation, interval overlap, lock/duration rules, accessible/blocked seats, split rooms, staff coverage, cancellation, timeout, repair |
| Application integration | 5 | Login/logout, personal scope, imports, three report formats, multi-generation lifecycle, stale publications, faculty leave |

The oracle family deliberately supplies enough room and staff resources, isolating calendar correctness. Separate operational tests exercise resource constraints. The independent validator checks final rows before the service accepts a candidate and at every publication transition. The UI browser script uses a temporary local database and verifies the student view after an admin publishes. No test-count claim includes individual assertions as separate test methods.

The fast SQLite suite is reproducible without external services. A full-scale institution deployment, multi-worker operation, external identity integration and physical accessibility assessment require separate evaluation.
