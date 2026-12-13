# Milestone 05 — Publication Desk technical implementation

## Intent and scope

A **proposed** UNidex workflow, not a validated customer requirement. An authorized staff member can prepare a student-safe bilingual release separate from internal work; a student sees only the most recent explicit release. Staff internal updates are *not* automatically published. Both experiences stay Arabic-first with English support. The design is intentionally narrower than a CRM.

## Student-safe publication boundary

| Private to staff | Permitted to student after explicit release |
|---|---|
| Internal stage, evidence-linked alerts, tasks, staff notes and history | Bilingual stage text and summary manually reviewed by staff |
| Draft content, editor, draft version and staff identities | Bilingual next step and action-required indicator |
| Release history, original incorrect/superseded snapshots, withdrawal reason | Curated requirements and published milestones |
| Internal partner assessments and BI analytics | Latest published date and student reference |

`/api/student/overview` never exposes `Case`, `CaseEvent` or the private `PublicationDraft` / `PublicationRecord` models. The staff preview endpoint uses **the same whitelisted application shape** and the same DOM renderer and CSS as the real student portal. A preview's publication timestamp is intentionally `null`: the interface says that the date will appear after publication.

## Database changes

`d81a730fa2b5_publication_desk.py` adds:

- `publication_drafts` — case unique, full bilingual JSON, base released version, draft revision, editor ID and UTC edit timestamp. Updates increment the revision and require expected draft/head versions.
- `publication_records` — unique `(case_id,version)`, kind (`legacy_import`, `published`, `corrected`, `withdrawn`), staff actor ID (null only for migrated/demo legacy imports), UTC timestamp, retained exact payload and optional staff-only withdrawal reason.

The migration is additive. On an existing M04 database, old `student_publications` records remain untouched; existing published snapshots receive a **legacy-import** audit entry with `actor_id=NULL`. This honestly records unknown pre-M05 authorship; it is not a fictitious staff approval. New synthetic seed records are likewise marked as fixture imports. Repeated restarts do not create new audit entries. Migration downgrade intentionally refuses to discard audit history automatically.

### API contracts

- `GET /api/cases/{id}/publication` — authorized staff-only overview; current release, draft, version and audit list.
- `PUT /api/cases/{id}/publication/draft` — save private content after Pydantic validation + CSRF; expected version checks.
- `GET /api/cases/{id}/publication/preview` — safe preview payload; does not mutate history.
- `POST /api/cases/{id}/publication/publish` — single transaction updates public snapshot, appends immutable-by-API record and consumes draft.
- `POST /api/cases/{id}/publication/withdraw` — requires reason + version + CSRF; hides snapshot from student and records withdrawal.
- `GET /api/student/overview` — student-scoped current published data; on withdrawal provides only a neutral review notice, never withdrawn text or reason.

The student cannot select another case, browse release history or access staff publication routes. `demo.staff` can only edit its assigned cases; the demo admin is permitted by existing staff roles. Invalid cross-locale action semantics (e.g., a needed document with `action_required=false`) are rejected. We cannot automatically verify factual claims typed by staff; staff remain responsible for release content.

### Concurrent edits and failure semantics

PostgreSQL uses `SELECT ... FOR UPDATE` on the associated case row; SQLite local demo serializes writes with `BEGIN IMMEDIATE`, then checks draft revision and released head version. Two near-simultaneous stale writers are rejected rather than silently overwriting a draft or double-publishing a version. An injected database commit failure leaves the draft, student snapshot and release audit unchanged, proving rollback in the SQLite test environment. **PostgreSQL concurrency has not been executed.** The audit is append-only through the API but is not cryptographically tamper-evident against direct database administrator edits.

### Data Analytics separation

Publishing and withdrawing never create `CaseEvent` rows and do not modify `Case.stage`, internal document statuses, staff workload, processing timestamps or the analytical exports. A deterministic test compares the complete analytics response and event CSV before and after an explicit publication. Internal case changes remain the sole basis for internal operational metrics.

## UX/design decision

The new **Publication Desk** is accessed from a Case Story, not added as another always-visible dashboard. It separates the private internal ledger and student-facing draft with two readable columns (stacked on narrower screens). It uses existing forest `#274E40`, ivory `#F6F3EC`, rust `#A4482F` and accessible outlined focus states, with Arabic-friendly system font fallback. The editor is bilingual rather than translating student copy automatically. Visible actions are save, preview, explicit publish, correction by re-publishing a revised draft, and audited withdrawal. The staff-only preview frame uses the real student components and warns that it has not been published.

## Deferred work

Real-browser QA on Windows, usability tests with nontechnical Arabic speakers, human copy approval, genuine PostgreSQL migration/view/concurrency tests, production-grade sessions, identity verification, tamper-evident audit, and stakeholder validation are all pending. Not suitable for real student records, admissions decisions or actual notification delivery.
