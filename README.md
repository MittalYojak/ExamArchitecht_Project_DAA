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

## Quick start — run locally

### 1. Prerequisites

Install [Python 3.12](https://www.python.org/downloads/) and, if cloning, [Git](https://git-scm.com/downloads). SQLite is built into Python; no separate database server, Node.js or Docker is needed for the local demo.

### 2. Download the project

```sh
git clone https://github.com/MittalYojak/ExamArchitecht_Project_DAA.git
cd ExamArchitecht_Project_DAA
```

Alternatively, select **Code → Download ZIP** on GitHub, extract the archive and open a terminal inside the extracted folder (the one containing `manage.py`).

### 3. Install and launch

Choose the commands for your terminal. Run each line in order.

**Windows — PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py demo
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
```

**Windows — Git Bash / UCRT64**

```bash
py -3.12 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe manage.py demo
./.venv/Scripts/python.exe -m uvicorn backend.main:app --port 8000
```

**macOS / Linux (Python 3.12 installed)**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py demo
.venv/bin/python -m uvicorn backend.main:app --port 8000
```

### 4. Open the application and sign in

Keep the terminal running and visit **[http://127.0.0.1:8000](http://127.0.0.1:8000)** in your browser.

| Username | Role |
|---|---|
| `admin` | Examination administrator — recommended for the full demo |
| `student` | Student (S00001) |
| `faculty` | Invigilator (F001) |

**Passwords:** The `manage.py demo` command prints randomly generated passwords for newly created accounts. Save them when they appear. Existing accounts retain their passwords; rerunning the command does not reset them.

Other local pages: [API documentation](http://127.0.0.1:8000/docs) and [project presentation](http://127.0.0.1:8000/presentation.html).

### 5. Stop or restart

Press **Ctrl+C** to stop the server. To restart later, open a terminal in the same project folder and rerun only the final Uvicorn command for your terminal from step 3. Your database and credentials persist; there is no need to reinstall dependencies or initialize the demo again.

### Troubleshooting

| Problem | Solution |
|---|---|
| `command not found` in Git Bash | Use the Git Bash commands with forward slashes, not PowerShell backslashes. |
| `py -3.12` not found | Install Python 3.12 with the Windows Python launcher. |
| Cannot find `manage.py` or `requirements.txt` | Open the terminal in the project root. |
| Browser cannot connect | Ensure the server is still running and use the local address above. |
| Port 8000 already in use | Change `--port 8000` to `--port 8001` and open http://127.0.0.1:8001 instead. |
| Login password unknown | Check the original demo provisioning output; passwords are not hardcoded. |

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
