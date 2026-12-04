# Algorithms and verification

## Graph model

For each student, iterate all unordered pairs among their k registrations. Increment both adjacency counts. A positive edge is a hard exclusion on overlapping student exam intervals. Its weight also counts the affected students if both exams fall on one day. Building the graph takes O(Σ k²) time and O(V+E) graph space. Backlog and elective labels have no power to weaken an edge.

Greedy colours vertices in input order with the smallest unused colour. Welsh–Powell orders vertices by descending degree and constructs one independent colour class per pass. DSATUR chooses maximum distinct neighbouring colours, then degree, then subject ID. The implementation maintains saturation sets and scans remaining vertices, giving O(V²+E) selection and update work plus colour discovery. Welsh–Powell repeatedly scans ordered vertices and tests adjacency; its cost depends on the number of passes and degrees. A greedy clique is a lower bound on abstract colours. An observed colouring supplies an upper bound. Calendar durations and resource availability add constraints after this abstraction.

## Calendar search

1. Build domains using holidays, permitted slots, locks, duration, seat totals, accessible capacity and available staff.
2. Select the smallest remaining domain, breaking ties by saturation, degree, registration count and subject ID.
3. Order values by preservation of prior assignments, added same-day clashes, values lost by neighbours, current utilization and calendar order.
4. Reserve slot demand. Remove overlapping values from neighbouring domains and record each removal on a reversible trail.
5. If a domain empties, undo and backtrack. If the weighted lower bound reaches the incumbent score, prune.
6. At a complete calendar, allocate rooms, seat candidates, match faculty, run the independent validator, evaluate the policy and retain improvements.

The search can have K^V calendar leaves. Domain checks add polynomial overhead. For the bound, already-placed same-day pairs and already-moved examinations cannot decrease as more variables are assigned. All omitted penalties are nonnegative. Ignoring them gives a valid lower bound. A valid complete incumbent gives an upper bound. A zero score certifies optimality. A completed exhaustive search can certify a nonzero score for calendar-only weights when resource checks have left no inconclusive branches.

## Resource allocation

Sort exam batches by decreasing registration count, processing accessibility requirements first. First-fit visits room identifiers in order. Best-fit prefers already-used rooms, a complete fit, and the smallest residual mismatch. Large batches can span rooms. The allocator backtracks through bounded room orders; if the first layout fails, scheduling also tries reversed ordering before moving to another calendar. Bounded packing can miss valid arrangements. An unsuccessful packing attempt alone supplies no infeasibility certificate.

Within each room choose a free seat with the fewest existing orthogonal same-subject neighbours, then preserve accessible seats when possible, then choose the smallest seat number. Student IDs are sorted within each allocation group. This is a seating heuristic, including when sharing is enabled; it does not promise a globally optimal alternating pattern.

Construct staff eligibility for each room duty from available faculty. Assign the most restricted duties first. Try the least-loaded eligible member and undo earlier choices when necessary. Check actual overlap of duty intervals and the faculty/day load limit. This backtracking matching enforces cross-slot capacity. A room hosting two compatible subjects needs the policy-defined number of invigilators once.

## Penalty normalization

Every normalized term lies in [0,1]. The aggregate is the weighted mean. A zero denominator uses one.

| Term | Numerator / normalizer |
|---|---|
| same_day | Same-day exam pairs / all student exam pairs |
| consecutive | Pairs one calendar day apart / all pairs |
| preparation | Successive exams less than two days apart before difficulty ≥4 / all successive pairs |
| period | Days between first and last scheduled exam / span of supplied slots |
| faculty | Sum of absolute deviations from mean faculty load / twice total duties |
| space | One minus occupied seats / usable seats in booked room-slots |
| travel | Successive same-day building changes / all successive exam pairs |
| load | Average student value of (peak daily exams − 1) / max(1, exams − 1) |
| stability | Previously scheduled exams moved / previous exam count |

## Repair and guarantees

Compare old/new registrations, changed room/faculty records and the previous calendar. First allow affected exams to move. Then include graph neighbours, then all exams. Existing explicit locks survive every phase. Validate each candidate with the same auditor. Stability is one configurable objective; the solver reports moved exam IDs. An improvement trace stores up to five incumbents with calendar and score.

FEASIBLE means a verified incumbent exists. OPTIMAL requires the stated certificate. INFEASIBLE requires an empty necessary domain or complete conflict/capacity search without an inconclusive resource branch. TIMEOUT_NO_SOLUTION means the limit arrived first. SEARCH_INCONCLUSIVE covers bounded packing and heuristic dead ends. Cancellation is visible independently. INVALID_INPUT identifies malformed or inconsistent source data.
