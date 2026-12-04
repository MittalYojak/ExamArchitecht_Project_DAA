# Synopsis and requirements

## Problem and objective

A department-level timetable can look valid while a student taking an earlier-semester backlog has two simultaneous papers. A colourable calendar can still lack accessible seats or enough available invigilators. ExamArchitect treats registration as the unit of demand and evaluates calendar, rooms, individual seating and staffing before accepting a schedule.

The project studies the trade-off between search effort and timetable quality under a fixed compute budget. The examination office supplies primary records and policy. The scheduler returns a version, its constraint decisions, nine penalty components and a separately checked allocation. A version becomes visible in personal portals only after authorization, validation, approval and publication.

## Acceptance map

| Requirement | Acceptance evidence |
|---|---|
| Cross-department, cross-semester, elective and backlog protection | Registration graph uses student identity across all subjects in a session |
| Date, holiday, exam-duration and lock rules | Permitted domains, independent audit and negative tests |
| Seat every registration | Split-room allocator, blocked and accessible seats, unique seat constraints |
| Shared versus separate rooms | Policy switch, interval reservation and room-wise plan |
| Faculty availability, daily limits and minimum coverage | Whole-calendar duty matching and pre-publication recheck |
| Manage academic entities | JSON table editing with create/update/delete, named CSV/Excel imports, referential and duplicate validation |
| Compare algorithmic alternatives | Three pure colourings, calendar baselines, bounded hybrid, seeded measurements |
| Repair a published session | Version parent, localized repair, expanded neighbourhood and validated new publication |
| Roles, reports and auditability | Server-enforced admin/faculty/student permissions, immutable snapshots, transaction log and scoped exports |

## Operating assumptions

The session identifier scopes one university examination calendar. Programme, department and semester are values on student and subject records. Each room belongs to one building. A slot lies within one local calendar day. An exam starts at the slot start and can finish earlier than the slot end. Rooms and invigilators reserve the full slot. Faculty unavailability covers overlapping slots. A seat number is one-based, row-major.

A student needing accessible seating requires a marked accessible seat. The demo does not model different accommodation categories, travel distances, extended individual durations or institution-specific eligibility rules. Daily staffing limits count duty assignments. The policy can require multiple invigilators per occupied room.

## Delivery decisions

The original plan proposes a technology stack and approximate table and page counts. The delivered local application uses an unbundled JavaScript UI, FastAPI, a portable SQL schema and snapshot-based academic records. PostgreSQL and SQLite use the same domain logic. Snapshot storage simplifies version reproduction; it also repeats academic data between versions. The initial schema is in backend/schema.sql. Changes to a live schema need a versioned migration before institutional use.

The optional Tier 3 extensions (annealing, min-cost flow, multi-campus travel, international benchmark ingestion and advanced fairness) are outside this release. Small instances already support certified calendar optimization under the conditions in the algorithm guide.
