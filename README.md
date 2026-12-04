<div align="center">

# ExamArchitect

### Automated University Examination Timetable Generation and Resource Optimization Using Graph Coloring and Constraint-Based Backtracking

**Design and Analysis of Algorithms — Academic Project**

**Group: 5C456**

### Submitted by

| Student name | Enrollment number |
| :--- | :---: |
| Yojak Mittal | 06614802724 |
| Tegjot Singh | 08314802724 |
| Ankul | 12014802724 |

</div>

---

## Project overview

A university examination office can import registrations, inspect elective and backlog conflicts, schedule exams, split candidates across rooms, assign individual seats and faculty, and publish an approved timetable. A disruption creates a new version. Students and faculty see their own published assignments. All demonstration records are synthetic.

![Measured experiments](experiments/measurements.png)

## Run on Windows

Use Python 3.12. From the extracted or cloned repository, run in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python manage.py demo
.\.venv\Scripts\python -m uvicorn backend.main:app --port 8000
```

Open **http://127.0.0.1:8000**. The provisioning command prints each new account's random password once. Save the three credentials for the demo. The administrator account is named `admin`, the student is `student` (S00001), and the invigilator is `faculty` (F001). Existing accounts retain their passwords. Keep the server terminal open. On macOS/Linux use `python3 -m venv .venv` and `.venv/bin/python` in the remaining commands.

## First demonstration

1. Sign in as admin. On **Overview**, select **Save current draft**. The default example contains 50 students, ten subjects and 183 registrations.
2. Inspect **Conflict explorer**. Choose a subject, inspect edge weights, and compare colour counts in **Algorithm laboratory**.
3. In **Scheduling studio**, run the hybrid solver with the default two-second budget. Open the calendar, inspect a room in **Seating planner**, and download attendance in **Reports centre**.
4. In **Scheduling studio**, validate, approve and publish. A separate browser profile can sign in as the student or faculty member.
5. Open **Disruption centre** on the published version, add a holiday on an exam day, then generate a repair. Compare moved subjects and search phases. Publish the revision to archive the predecessor.

The department, college and university benchmark sizes are available from **University data**. For a live full-workflow demo, use micro or small. Timing data and scale limits are documented in the [experimental report](docs/experiments.md).

## Architecture and deployment

Python/FastAPI provides the API and serves the self-contained browser application. SQLite provides the default local database. Docker Compose runs the same service with PostgreSQL. Inputs, configuration, parentage and results are snapshotted. Normalized assignment, seating and duty tables support personal queries and database-level uniqueness checks.

For Compose, set a random alphanumeric `EXAM_DB_PASSWORD` in your shell or a local `.env` file (ignored by Git), then:

```sh
docker compose up --build -d
docker compose exec office python manage.py demo
```

Use one application process. The bounded worker queue and cancellation flags are process-local. A service restart marks interrupted jobs. Session cookies last eight hours. Provision additional accounts with `python manage.py user --login alice --role faculty --identity F002`. Bind the local demonstration service to loopback. External institutional deployment requires an appropriate HTTPS and identity-management setup.

## Reproduce the checks

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests
python -m playwright install chromium
python -m tests.browser_smoke
python -m experiments.measure
python -m datasets.generate --size small --profile backlog --seed 17 --output sample.json
```

The 350-case suite includes randomized graph invariants, an exhaustive calendar oracle, independent audit failures, file import/export, role boundaries, publication races, and repair. The separate browser test exercises login, rendering, generation, publication, download, repair and the student portal. CI also runs a publication workflow on PostgreSQL.

## Submission materials

| Material | Location |
|---|---|
| Original project plan | [Project plan](docs/project-plan.md) |
| Synopsis and requirements | [SRS](docs/SRS.md) |
| System and database design | [Architecture](docs/architecture.md) |
| Algorithms, proofs and normalization | [Algorithms](docs/algorithms.md) |
| API contract | [Interactive reference when running](http://127.0.0.1:8000/docs) and [API guide](docs/API.md) |
| Measurements and charts | [Experiment report](docs/experiments.md), [CSV](experiments/results.csv) |
| Testing evidence | [Testing report](docs/testing.md) |
| Demonstration and user manual | [User manual](docs/user_manual.md) |
| Presentation | [Slide source](web/presentation.html). Open the HTML directly or visit /presentation.html on the running server. Use arrow keys to present. |
| Sample data | [Seeded example](datasets/micro.json) |
