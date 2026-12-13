# M02 analytical data dictionary — descriptive, reproducible, synthetic

**Grains:** case = one synthetic journey; requirement = one expected document *row*; task = one assigned action; event = one historical recorded operation. A stage exit is a transition *event*, not one unique student. Current snapshots and historical flows must never be combined without naming both denominators.

**Time convention:** persisted timestamps are UTC-naive (a defined demo convention, not best practice for future production). Current-stage age and exited-stage duration measure *real elapsed time*. Tasks and intended intake deadlines are compared to the *local date* in `Asia/Kuala_Lumpur`. A midnight crossing is not automatically a full elapsed day.

| Metric | Precise definition | Missing data and interpretation |
|---|---|---|
| Days in current stage | `floor((UTC now - stage_started_at)/86400 seconds)` for valid nonfuture start | Future/invalid start → `null` and `UNKNOWN_STAGE_AGE`; never forced to 0 |
| Intake proximity | `(intake_date - today's MYT date).days` | Unknown date → `null`, alert to confirm; negative means past |
| Overdue follow-ups | Count each task where `completed_at IS NULL` and `due_date < MYT today` | Due today does not count; counted as tasks, not cases |
| Staff workload | Count non-Completed cases by **staff ID**; display name disambiguated if duplicated | Null owner is `Unassigned`; does not measure productivity or effort |
| Case count by stage | Current number of cases at each stage | Current snapshot only, not throughput |
| Stage throughput | Number of recorded `stage_changed` events by `from_stage` | Reopened cases may exit a stage more than once; initial entering events are not exits |
| Completed stage duration | Per stage, count, minimum, median and maximum *elapsed 24-hour days* in recorded exits | Prefer full-precision `elapsed_seconds`; M01 events use legacy `elapsed_days`. No exit → unavailable, never 0 |
| Missing-document frequency | Count requirement rows in `missing` status, grouped by `label`; separately count received, correction, verified | No requirement rows does not prove completeness. A received requirement is not yet verified |
| Correction-reason counts | Count `document_status_changed` events entering correction by allowed reason | Historical flows, not current correction prevalence. Seeded correction status is not a recorded change |
| Stage review flags | Number of active cases with stage age exceeding *proposed* 14-day threshold | These flag reviews, not causal bottlenecks; future ages are unknown |
| Verified delay reasons | Empty until evidence classification is approved and recorded | Do not infer responsibility from stage age or document corrections |
| Decision queue | One highest-priority alert per case (urgent, then watch, then informational; intake proximity tiebreaker), up to four cases | **Rule-based proposed actions**, not predictions, approvals, or proven benefits |

## Event contract for new stage changes

```json
{
  "from_stage": "Document collection",
  "to_stage": "Application submitted",
  "from_stage_id": 2,
  "to_stage_id": 3,
  "stage_started_at_utc": "2026-11-18T08:00:00Z",
  "elapsed_seconds": 172800,
  "elapsed_days": 2.0,
  "reason": "Reviewed and submitted"
}
```

`elapsed_seconds` derives from the **single timestamp** used for state change and event creation in the same transaction. `elapsed_days` retains compatibility with Milestone 01 export; new analytics prefers seconds. Values must be nonnegative and finite. Duplicate references to the *same event ID* are counted once; two distinct exits, even after reopening, are counted as two legitimate events.

## Independent analytical reconciliation

`backend/tests/test_milestone02.py::test_deterministic_metrics_match_manual_and_sql_results` builds three synthetic cases and five history events at a fixed clock (`2026-11-21T00:30:00Z`), then verifies API/Python against independent SQLite SQL queries:

| Measure | Manually calculated result |
|---|---:|
| Total/current active cases | 3 / 2 |
| Overdue open tasks | 1 (due 20 Nov; due 21 Nov is not overdue) |
| Current document statuses | 1 missing, 1 received, 0 correction, 2 verified |
| Active staff workload | Alex 1, Taylor 1 (completed case excluded) |
| Stage exits | Document collection 2; Application submitted 1 |
| Document collection exit duration days | [2,4], median 3 |
| Application submitted exit duration days | [0.5], median 0.5 |
| Historical correction events | 2 unreadable; current correction requirement count 0 |
| Unknown intended intake | TEST-B null, not 0 days |

Separate tests verify reopened stage exits, same-name staff separation, rollback consistency, future stage timestamps and full 24-hour UTC boundaries.

## SQL view status

`sql/analytics_views.postgres.sql` defines `v_case_stage_age`, `v_open_overdue_followups`, `v_stage_exit_events`, `v_stage_duration_distribution`, `v_document_corrections`, `v_current_document_status_frequency`, and `v_staff_workload`. They use consistent elapsed UTC durations and local-date task deadlines. **These views were reviewed and authored, but not executed against PostgreSQL:** no accessible PostgreSQL/Docker runtime in this environment. The deterministic reconciliation is against SQLite, not a substitute for PostgreSQL integration testing.

**Evidence limits:** Seven synthetic demo cases are not an actual customer sample. No significance tests, causal delay attribution, partner rankings, prediction, verified acceptance outcomes or real operational improvements are claimed.

## M03 workload reconciliation update

Contract: `workload_by_staff` emits **one row for every staff member visible under the requesting user's authorization scope, including zero active cases**. Admins see all staff (including zero-case accounts); non-admin staff see their own row, even if zero cases are assigned. An additional `staff_id = null / staff = Unassigned` bucket appears only when the requester's scope actually contains one or more unassigned active cases (currently admin only). Active means stage name is not `Completed`. Duplicate display names remain distinct by `staff_id` and gain an ID suffix in API labels. SQL global view `v_staff_workload` includes all staff via LEFT JOIN plus the conditional Unassigned row. **PostgreSQL view execution remains unverified.**

## M03 Power BI extract

See [Power BI data model](POWERBI_DATA_MODEL_M03.md) for the nine CSV files, exact table grain, snapshot-versus-event distinctions, field keys, data-quality classifications, and practical management questions. This synthetic extract's event facts do not reconstruct document states that were never recorded; missing elapsed durations remain null, never zero.
