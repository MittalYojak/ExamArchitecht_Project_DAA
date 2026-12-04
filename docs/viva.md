# Viva preparation

| Question | Speakable answer |
|---|---|
| Why use registrations to build the graph? | The same student can cross departments, semesters and elective groups. Their registration is the evidence that two subjects conflict. |
| How is an edge weight calculated? | Each student contributes one to each unordered subject pair they take. Duplicate registrations are rejected first. |
| Why does graph colouring model exams? | A colour groups nonadjacent vertices. Those exams can share an abstract session without a student clash. |
| What does DSATUR prioritize? | The number of distinct colours already assigned to adjacent vertices. The weighted degree and saturation count answer different questions. |
| Is DSATUR always best? | No. On the supplied 25-subject graph DSATUR used ten colours and greedy used nine. Ordering affects the result. |
| What is a valid lower bound? | Every clique needs distinct colours. A discovered clique is a lower bound even when it is smaller than the maximum clique. |
| How do MRV and forward checking differ? | MRV chooses the variable with the fewest values remaining. Forward checking removes values a new choice rules out. |
| Why undo domain updates? | Each sibling branch must begin from the exact domain state before the previous trial. |
| Why can the score bound prune a branch? | Assigned same-day pairs and already-moved exams cannot disappear later in that branch. All other penalties are nonnegative. |
| Why can the solver return inconclusive? | Bounded room packing or a greedy dead end may miss a feasible solution. Neither is a proof. |
| Why is splitting different from textbook bin packing? | A single exam can occupy several rooms; individual candidates remain indivisible and some require accessible seats. |
| How is faculty allocation modelled? | Each occupied room needs eligible faculty. Matching decisions across slots also share daily workload limits and forbid overlapping duties. |
| Why run an independent audit? | The auditor reconstructs each student's agenda and each room's use from output records. It can catch a violated invariant even if a generator step accepted it. |
| How does repair work? | It starts with affected exams, expands to neighbours, then allows a whole-session search. The stability term counts previously scheduled exams moved. |
| Why keep immutable versions? | The office can reproduce what was published and prevent an older draft from silently replacing a newer decision. |
| Does the largest experiment schedule 20,000 students end to end? | It constructs and colours the 600-subject conflict graph. The full room, seat and faculty experiments cover 50 and 250 students. |
| What did the three presenters cover? | Algorithms and experimental evidence; resource allocation and server lifecycle; administration, portals and validation. Record actual contributions separately. |
