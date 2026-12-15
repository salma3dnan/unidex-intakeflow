# M11 — Security, private documents, audit and backup (Phase 6)

Status date: 2026-12-15. Scope: branch `upgrade/m11`. **The deployed staging site remains synthetic-data-only**
(owner decision). This file separates what is *implemented and tested* from what is *designed but not built*.

## 1. Implemented and tested

| Control | Where | Test |
|---|---|---|
| Production fails closed (no demo data, Secure cookies, allowed hosts, no SQLite) | `settings.py`, `startup_policy.py` | `test_production_*` |
| Staff-only research dashboard and CSV export (401 without a staff session) | `research_admin.py`, `/api/staff/research/*` | `test_research_dashboard.py` |
| CSV export guarded against spreadsheet formula injection, `Cache-Control: no-store`, audit line `research_export staff_id=…` | `research_admin._cell` | `test_research_dashboard.py` |
| Public assistant: strict input model (3–300 chars, no extra fields), rate limit 30/hour per address, refuses questions with emails/phone/ID numbers, question text never stored or logged, no external AI call | `assistant.py` | `test_assistant.py` |
| `ASSISTANT_PROVIDER` other than `none` stops the app at startup (no half-configured AI) | `assistant.provider()` | `test_assistant.py` |
| Research files (`data/research`) are not web-served; only verified values are exported to the public directory | `export_directory.py`, routes | `test_directory.py`, `test_security_m11.py` |
| No route accepts file uploads; public site has no file inputs | — | `test_security_m11.py` |
| Personal data in research inputs: chief-executive names dropped, only generic institutional emails kept | `import_jpt_register.py` | `test_research_dataset.py` |
| Existing audit trail: case events, enquiry events, publication records, deletion log without personal data, auth/rate-limit log lines | M09/M10 models | existing suites |

## 2. Private document storage — architecture (NOT built; no documents can be uploaded today)

Student documents (passport, transcripts, offer letters) must not be handled until this is built, reviewed and
approved, and never on the current free staging.

- **Storage:** private object storage bucket (S3-compatible) with public access blocked at the bucket/account level,
  server-side encryption, versioning, separate bucket per environment. Never `frontend/`, never the repo, never
  the app container's disk.
- **Keys:** object keys are random UUIDs, not names or passport numbers. Metadata (owner case, type, size, SHA-256,
  uploader, created_at, retention_until) lives in PostgreSQL.
- **Upload:** authenticated, CSRF-checked; server issues a short-lived (≤5 min) pre-signed PUT for one key with
  size and content-type limits (PDF/JPEG/PNG, ≤10 MB); the server records the object only after verifying size,
  type (magic bytes) and hash. Malware scanning before staff can open it.
- **Download:** authorization on every request — a student only for objects linked to *their* account's case; staff
  by role. Response is a ≤60 s pre-signed GET with `Content-Disposition: attachment`. Every view/download is an
  audit event.
- **Retention/deletion:** retention period approved by UNidex; deletion removes all object versions and writes a
  `DeletionLog` entry without personal data.
- **AI:** documents and student records are never sent to an external AI service.
- **Free option:** none of the free tiers in use (Render Free, Neon Free) provide private object storage; a provider
  must be chosen and approved by the owner before this is built.

## 3. Audit log requirements (gaps to close before real data)

- Persist staff security events (login success/failure, role changes, exports, document access) in a table, not
  only in process logs, with 12-month retention and admin-only read access.
- Research data changes are audited through Git history (each batch is a commit on `upgrade/m11`).

## 4. Backups

- **Current staging (Neon Free):** Neon documents a 6-hour instant-restore window capped at 1 GB of history and one
  manual snapshot on the Free plan, with no daily backups — adequate only for synthetic data.
  Before any schema change: take a manual snapshot or `pg_dump` and keep it offline.
- **Before real student data:** daily automated backups retained ≥14 days, restore tested quarterly, encrypted
  backups, plus object-storage versioning for documents. This needs a paid or institutional plan and the owner's
  approval.

## 5. Owner decisions still required

1. History rewrite to remove personal staff emails that remain in commit `00eedd2` of `upgrade/m11` (force-push).
2. MQA MQR: its robots.txt disallows `/MQR/`; programme accreditation data needs MQA permission/export or
   per-institution official pages.
3. Choice of private document storage and backup plan before real student data.
4. Any AI model provider (and its data terms) before `ASSISTANT_PROVIDER` is extended.
