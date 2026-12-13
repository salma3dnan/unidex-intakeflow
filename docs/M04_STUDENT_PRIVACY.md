# M04 student privacy and data classification

All records here are **synthetic**. The demo is NOT approved for real student data.

| Domain object | Staff API | Student API |
|---|---|---|
| Staff member, assignment and analytics | Assigned staff/admin only | Never |
| Internal Case / CaseEvent messages and payloads | Authorized staff | Never |
| Follow-up task, internal corrections, private delays | Authorized staff | Never |
| StudentPublication reference/program/stage/summary/action | Not yet surfaced in staff UI | Only authenticated case owner **when explicitly published** |
| StudentPublicRequirement statuses/instructions | Not yet surfaced in staff UI | Only authenticated case owner **when explicitly published** |
| StudentPublicMilestone approved narrative/date | Not yet surfaced in staff UI | Only authenticated case owner **when explicitly published** |
| Unpublished records | Stored internally | No publication payload (404 for direct case route) |

**Publication rule:** the existence of a staff case does not imply permission to display its stage or event history to the student. The public snapshot is curated separately and must have a publish flag and timestamp. An internal staff-side change never changes published content automatically. Absence of a public field means **unknown/not published**, not zero or approved.

Student account IDs are not used as client-provided filters. The server obtains the authorized `case_id` from the signed student session. Role cookies are separate. Cross-student GETs and staff/analytics access are tested, as are CSRF logout, unchanged public snapshots after internal updates, and publication revocation.

**Future security needs:** authenticated staff review/publish/revoke workflow and publication audit, generic login throttling, MFA/lockout policy, session invalidation and rotation, TLS with `COOKIE_SECURE`, production secret management, consent/privacy notice, data retention/deletion policy, penetration testing, institutional rules/contract review and lawful personal-data processing approval.
