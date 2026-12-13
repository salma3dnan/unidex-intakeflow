# M06 — Stakeholder decisions and prioritized issue log

## Requirements / decisions register

| ID | Requirement or decision | Evidence/source | State | Owner of confirmation |
|---|---|---|---|---|
| R-01 | Staff and student interfaces are separate, Arabic default with English switch | Project Director instruction and working code | Engineering requirement implemented; user acceptance pending | UNidex operations + student representatives |
| R-02 | Internal records do not appear to the student without explicit staff publication | Director instruction; API tests | Implemented in prototype; customer policy unvalidated | UNidex decision owner |
| R-03 | Staff can save private bilingual draft, preview, publish, correct and withdraw with audit history | Director instruction; automated API tests | Implemented in prototype; operational roles not approved | UNidex management |
| R-04 | Final published wording is accurate and appropriate | Human editorial judgment; no external institutional feed | Pending definition of approving role and approved statements | UNidex operations |
| R-05 | Arabic terminology, communication cadence and date interpretation | Proposed MSA catalog | Pending user research and language acceptance | Arabic-speaking staff/students |
| R-06 | Permissions and data fields approved for a real pilot | Only synthetic data and demo accounts used | **Not approved**; do not use real data | UNidex + privacy/legal owner |
| R-07 | Pilot measurements and success thresholds | Proposed in partner kit | Proposed; no baseline collected | UNidex management |
| R-08 | PostgreSQL deployment and production identity controls | Code prepared, runtime not verified | Blocked/pending; no production approval | Engineering / security |

No interview, approval or measurable business outcome has occurred in this milestone.

## Defect and improvement log — ranked

| Priority | Item | Evidence | Status / next action |
|---|---|---|---|
| P1 / acceptance blocker | Real desktop/mobile Arabic/English flow unverified | Remote Windows device offline; prior Chromium navigation blocked by environment | Pending genuine Chrome run; collect specified screenshots and console/focus findings |
| P1 / deployment blocker | PostgreSQL migrations, views and concurrent publishing unverified | No `postgres`, `pg_ctl`, `psql`, `docker` or `podman` available in isolated runtime | Run isolated PostgreSQL acceptance before production deployment |
| P1 / privacy | Real student data onboarding/identity/security governance absent | Demo credentials; ephemeral secret fallback; customer requirements unvalidated | Synthetic-only pilot; do not expose to public network or load real documents |
| P2 / corrected | Publish button could unlock before the iframe had actually rendered | M05 `preview()` set `previewed=true` immediately after API response | M06 requires same-origin iframe-ready signal and reviewer checkbox; Node state-machine regression added; real browser still pending |
| P2 / corrected | Neutral student wording not always used for unknown stage/next step | M05 student badge selected `noAction` whenever `action_required=false`, except unknown requirements | M06 selects “pending verification” if stage or next step is also unknown |
| P2 / known | Editorial accuracy of entered bilingual claims not machine-verifiable | No authoritative university/visa integration; staff can enter free text | Human sign-off process to be decided; no automatic outcome claim |
| P2 / known | Staff preview acknowledgment enforced only in the UI, not attested server-side | API `publish` requires CSRF, authorization and version, but not a server-side preview record | Retain as explicit limitation; add server-side attestation only if pilot risk justifies it |
| P3 / known | No automated client communication | Out of scope by instruction | Do not add messaging during acceptance phase |
| P3 / known | React migration / PBIX not delivered | Existing vanilla JS and validated exports are preserved | Defer until value/requirements and browser acceptance confirmed |

Severity describes risk of acceptance or real use, **not evidence of actual student harm**. Items are kept open unless an implementation and the specific test are verified.
