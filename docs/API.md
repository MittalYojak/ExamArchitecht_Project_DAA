# API guide

Start the service and open /docs for the interactive OpenAPI schema. All routes below use the /api prefix. Login returns an HTTP-only cookie. Endpoints return HTTP 401 for absent authentication, 403 for an unauthorized role, and 422 for invalid scenario data or an invalid lifecycle transition.

| Method and route | Role | Input or response |
|---|---|---|
| POST /login, POST /logout, GET /me | Account | Login accepts login and password. Me returns identity and role. |
| GET /samples/{size} | Admin | Query parameters seed and profile; validated scenario |
| PUT or GET /drafts/{session} | Admin | Complete scenario snapshot |
| POST /import | Admin | Scenario, kind (csv/xlsx), target table and base64 content; returns validated replacement |
| POST /workbook | Admin | Scenario to multi-sheet XLSX |
| POST /conflicts | Admin | Scenario to weighted adjacency, component list, rankings, clique and colourings |
| POST /runs | Admin | Scenario, session, seconds, method, optional published parent. Returns 202 and job ID. |
| GET /runs, GET /runs/{id} | Admin | Recent versions or a single version including progress counters, input and result |
| POST /runs/{id}/cancel | Admin | Signal cooperative cancellation |
| POST /runs/{id}/validate, approve, publish | Admin | One lifecycle transition at a time |
| GET /reports/{id}/{kind}/{fmt} | Admin | Timetable, attendance or duties in CSV, XLSX or PDF |
| GET /benchmarks, GET /history | Admin | Recorded measurements or audit events |
| PUT /availability/{session}/{faculty} | Admin or matching faculty | JSON with slots array; replaces this user's submitted unavailable slots |
| GET /personal/{session} | Student or faculty | Own published rows |
| GET /personal/{session}/report/{fmt} | Student or faculty | Own PDF, CSV or XLSX |

## Example integration

Read datasets/micro.json into an object. Sign in with a local account, PUT the object to /api/drafts/winter-2026, then POST the following envelope with an HTTP client retaining the session cookie:

```python
from pathlib import Path
import json, os, time, httpx
with httpx.Client(base_url="http://127.0.0.1:8000") as client:
    client.post("/api/login", json={"login":"admin","password":os.environ["EXAM_ADMIN_PASSWORD"]}).raise_for_status()
    scenario = json.loads(Path("datasets/micro.json").read_text())
    response = client.post("/api/runs", json={"scenario":scenario,"seconds":2,"method":"hybrid"})
    response.raise_for_status()
    job = response.json()["id"]
    while True:
        version = client.get(f"/api/runs/{job}").json()
        if version["stage"] not in ("Queued","Running"):
            break
        time.sleep(0.2)
    print(version["stage"], version["result"]["status"] if version["result"] else "")
```

A result includes the assignment map, one seat per exam registration, duties per occupied room, normalized penalties, search counters, timeout/cancellation flags, recorded rejection reasons and accepted incumbent summaries. Disruptions use the same generation route with an edited scenario and a published parent ID.
