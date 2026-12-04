# User manual and demonstration script

## Administrator

After login, the office opens a saved draft for winter-2026 or a seeded micro dataset. Save the draft before a faculty member submits availability. To create a session, enter its new identifier on Overview and save. To reopen one, enter its identifier and select Load session.

In University data, each selector exposes a full collection of records. Add or remove array entries or edit fields, then validate and save. To switch populations, select scale, registration profile and seed. Import a CSV to replace the chosen collection. Importing an Excel workbook replaces all recognized sheets atomically in the working scenario. Export the Excel template first to get all column names. Arrays such as allowed slots are JSON text inside a cell. Graphs and results use the current working draft. Saving persists it.

Conflict explorer displays the weighted neighbourhood of the selected subject. The canvas shows its twelve highest-weight neighbours. The table includes every neighbour. The matrix covers the highest-degree 45 subjects for readability. The API provides the complete sparse graph. Algorithm laboratory compares three current pure colourings and displays the measured experiment series.

Scheduling studio takes a solver, time budget and policy weights. Keep hybrid and two seconds for the first demonstration. The server executes the job in the background. Inspect the status, node count, recorded reasons, individual penalties and score. A solution can exist even when the search limit expired.

Calendar filters intersect department, student semester and subject text. A manual move pins an exam in a new working draft. Generate to check all consequences. Room policy changes affect subsequent runs. Seating planner shows blocked seats, accessible positions, student identifiers, subject codes and attending invigilators. Printing uses the browser's print dialog.

Validate, then approve, then publish a generated version. Reports identify the lifecycle stage. A second version based on a stale publication cannot replace the current one. Open prior snapshots and their audit events in Audit history. To repair, open the published version, choose a disruption and create a repair draft. After generation inspect the moved subjects and phases in Disruption centre. Run the approval workflow again.

## Faculty and student

Use separate browser profiles for concurrent roles. Students see their published dates, times, exam codes, rooms and seats. Faculty see their duties and can replace their list of unavailable slots for a saved session. An empty list clears the self-declared leave. Availability also respects the base faculty record. A change after publication calls for a new repair; the published version is a historical snapshot. Both roles can download a personal PDF. Session IDs must match the office's identifier.

## Ten-minute walkthrough

| Minutes | Demonstration | Examiner prompt |
|---|---|---|
| 0–2 | Load micro, inspect elective/backlog registrations and one weighted neighbourhood | What exactly does an edge weight count? |
| 2–3 | Compare the same graph under three colouring methods | Does a 7-colour solution guarantee seven real sessions? |
| 3–5 | Run hybrid; inspect score and rejected placements | What can a time-limited solver certify? |
| 5–6 | Inspect a split exam, accessible seat and room duty | Why must a shared room be staffed once? |
| 6–8 | Validate, approve, publish; log in as student | How does the server restrict private rows? |
| 8–10 | Declare a holiday, generate a revision and compare moves | How does a locked exam change repair feasibility? |

For a deterministic fallback, run the greedy calendar algorithm on the unmodified micro seed 42 before the presentation. Keep that saved version in Audit history.
