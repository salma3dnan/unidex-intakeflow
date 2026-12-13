# Milestone 03 — Synthetic decision-intelligence extract and BI model

**Status:** executable CSV export and independent SQL row-count regression tests verified in isolated SQLite. **Power BI PBIX is NOT produced or tested.** No customer data, actual business outcomes or validated partner rankings.

## Decision first

**Daily management question:** Which case should a member of staff review next, what recorded evidence triggered the alert, and what action is proposed? `decision_action_queue.csv` provides one recommended row per prioritized case. It is a *rules-based proposed action*, not a prediction or measured intervention result. Never treat alert count as employee productivity.

**Further questions**

1. Are unverified document requirements concentrated in particular workflow stages? Join `dim_case` with `fact_document_snapshot` by `case_id`, then with `dim_stage` by `current_stage_id`. This is **current-state exposure**, not historical processing loss.
2. How long were *exited* stages for recorded transitions? `fact_stage_transition` joined to `dim_stage` through `from_stage_id`, filtered to `duration_quality IN ('exact_elapsed','legacy_elapsed')`. Show observation count and distribution; for tiny samples do not infer typical partner performance.
3. What follow-ups are overdue as of a chosen Malaysia local date? `fact_followup_snapshot` records today's task state, using `is_completed=0` and `due_date < local calendar date`. Never infer historical overdue status prior to capture.

## CSV schemas, grain and relationship keys

| File | Grain | Join / definition |
|---|---|---|
| `dim_case` | one case at export instant | PK `case_id`; currently assigned staff, stage and intake date; no student alias |
| `dim_stage` | one configurable workflow stage | PK `stage_id` |
| `dim_staff` | one fictional user account | PK `staff_id`; anonymized `STAFF-###` display key, not real name |
| `dim_date` | one calendar day | PK `date` ISO date; cover all observed/due/intake/as-of dates (not projected business milestones) |
| `fact_stage_transition` | one *stage_changed* event | PK `event_id`; FK case/from/to stage; `duration_quality`; null elapsed duration when not documented |
| `fact_followup_snapshot` | one task's state at export | PK `task_id`; FK case, due date; completed timestamp only when recorded |
| `fact_document_snapshot` | one requirement's current state | PK `requirement_id`; FK case, status, last recorded update timestamp |
| `fact_document_correction` | one recorded transition into correction | PK `event_id`; FK case, reason; seeded correction statuses do **not** create historical correction events |
| `decision_action_queue` | one chosen highest-priority alert for each of up to four cases | Rule code, supporting evidence and suggested action; sorted by priority; **not** a numerical scoring model |

Power BI relationships: `dim_case[case_id]` one-to-many all fact `case_id` fields; `dim_stage[stage_id]` one-to-many `dim_case[current_stage_id]`; use one active stage relationship to `fact_stage_transition[from_stage_id]`, with the target-stage relationship inactive or duplicated stage lookup. `dim_staff[staff_id]` one-to-many `dim_case[assigned_staff_id]` (null indicates unassigned). Date dimension to due/intake/exit dates requires Power Query date-only columns derived consistently from the documented UTC/local time convention. Never use multiple active ambiguous filter paths.

## Missingness and historical integrity

- `dim_case` and the follow-up/document fact tables are snapshots. They do **not** reconstruct past task/document states. Only event facts can support a historical transition claim.
- Stage duration uses measured `elapsed_seconds` when present, then legacy `elapsed_days`; otherwise the duration is blank and `duration_quality=unknown_duration`.
- A staff member with zero assigned active cases must appear as 0, while an actual unassigned case is a separate *Unassigned* workload grouping in the API/SQL view.
- Reopened cases generate multiple legitimate stage exits. A stage exit count counts events, not unique students.
- The export refuses non-demo `case_code` patterns and excludes student aliases, sensitive documents, notes, credentials and free-text case event messages. It is not a safe production export, nor a substitute for a full data-classification review.
- The as-of UTC timestamp must be later than the last recorded fact; no future information is misrepresented as a historical snapshot.

## Generate the exports

After launching an Alembic-migrated **synthetic only** database from the project root:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'backend')
.\.venv\Scripts\python.exe scripts\export_powerbi.py --output exports\demo_new --as-of 2026-11-23T12:00:00Z
```

Substitute an accurate **current or later UTC as-of time**. The exporter refuses an existing output folder and any case code not matching the clearly synthetic `IF-0001`-style pattern. Use a fresh output folder per run. Re-run the automated checks with `.\.venv\Scripts\python.exe -m pytest backend\tests -q`.

Sample rows are in `samples/powerbi_synthetic_demo/`. They were produced from an isolated seeded database after five controlled synthetic API operations. The dataset contains **seven cases**, **two stage exits**, **seven follow-ups**, **13 document status records**, **one correction event**, and **four suggested-action rows**. `EXPORT_MANIFEST.json` records the row counts and caveats. No PBIX is claimed.

## Validation strategy

`backend/tests/test_bi_export.py` compares the CSV row counts with independent SQL counts for each table, ensures exact stage changes have matching stage IDs, verifies that missing durations remain unknown, refuses existing outputs and non-demo case codes, and scans all CSVs for aliases and password material. `backend/tests/test_milestone02.py` retains earlier deterministic calendar and time-basis reconciliation tests.
