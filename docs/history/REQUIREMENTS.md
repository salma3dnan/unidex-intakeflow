# Requirements and assumptions register — 2026-11-20

Status terminology: **Confirmed directive** = specification given by project owner; **Hypothesis** = candidate product behavior; **Pending client** = requires UNidex discovery; **Technical assumption** = engineering choice to validate.

| ID | Type | Statement | Decision / evidence |
|---|---|---|---|
| R-01 | Confirmed directive | Keep customer-specific workflows unvalidated until interviews | Synthetic-only demo, explicit labels |
| R-02 | Confirmed directive | Show why a case needs attention and what action may help | Evidence-linked deterministic attention engine |
| R-03 | Confirmed directive | Preserve significant changes and avoid silently rewriting stage history | Append-only API event creation; no update/delete event endpoint |
| R-04 | Confirmed directive | Deliver a sign-in → case update → analytics vertical slice | Implemented in milestone 01; backend-tested |
| R-05 | Confirmed directive | No public GitHub publication without approval | Repository not published |
| H-01 | Hypothesis | 14 days in any stage should trigger a review | Configurable constant in `attention.py`; not validated |
| H-02 | Hypothesis | Intake within 30 days + an unverified requirement merits attention | Configurable constant in `attention.py` |
| H-03 | Hypothesis | `missing/received/correction/verified` are sensible document states | Pilot-only |
| H-04 | Hypothesis | Stage transitions should move only to an adjacent stage | Controls misleading skips; needs client validation |
| P-01 | Pending client | Exact real workflow stages and any exception paths | Discovery Q1, Q13 |
| P-02 | Pending client | Required data fields, roles and permissions | Discovery Q9–10 |
| P-03 | Pending client | Attention thresholds and escalation owner | Discovery Q2, Q6–7 |
| P-04 | Pending client | Partner reporting sample-size standards | Discovery Q8, Q14 |
| P-05 | Pending client | Success criteria for a pilot | Discovery Q15 |
| T-01 | Technical assumption | Kuala Lumpur local calendar date for deadlines; UTC stored event timestamps | Must validate timezone for other locations |
| T-02 | Technical assumption | SQLite supports isolated offline development; PostgreSQL in target deployment | Migration supplied, PostgreSQL container not yet tested |
| T-03 | Technical assumption | Static accessible JS client used for offline executable slice | React/TS migration deferred due unavailable npm registry |

**No requirements have been approved by UNidex.**
