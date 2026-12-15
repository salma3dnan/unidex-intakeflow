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
| No `UploadFile` routes; document uploads are behind a disabled-by-default flag; public pages have no file inputs | `documents.py` | `test_security_m11.py`, `test_documents.py` |
| Personal data in research inputs: chief-executive names dropped, only generic institutional emails kept | `import_jpt_register.py` | `test_research_dataset.py` |
| Existing audit trail: case events, enquiry events, publication records, deletion log without personal data, auth/rate-limit log lines | M09/M10 models | existing suites |

## 2. Private document storage — implemented and tested, **disabled by default**

`backend/intakeflow/documents.py` (tests: `test_documents.py`). Uploads stay off unless `DOCUMENT_UPLOADS_ENABLED=true`.
Turning them on for real students still needs a private object-storage backend with backups and the owner's approval.

- **Refusals:** production refuses the local backend. A storage folder inside the repository or web root is refused.
- **Encryption at rest:** Fernet (AES-128-CBC + HMAC-SHA256). The key is a server secret (`DOCUMENT_ENCRYPTION_KEY`). Files are stored under a random 128-bit name; the original filename is never stored.
- **Accepted files:** PDF, JPEG or PNG only, checked by magic bytes, up to 10 MB. The SHA-256 of the plaintext is recorded.
- **Access:**
  - A student lists and downloads only their own documents. Another student's ID returns 404.
  - Staff need to be an administrator or the staff member assigned to the student's case.
  - Only an administrator can delete.
- **Uploads** require the student CSRF token. Downloads are `attachment` with `no-store` and `nosniff`.
- **Deletion** removes the ciphertext (crypto-shred), marks the row deleted and writes a `DeletionLog` entry without personal data.
- **Audit:** every upload, download, denial and deletion writes an `audit_events` row with identifiers only.
- **AI:** documents are never sent to an AI service. The assistant receives only the question and public verified records.

### Role-based access summary
| Action | Student | Staff | Admin |
|---|---|---|---|
| Own documents | read/upload | — | — |
| Student documents | — | only if the case is assigned to them | yes |
| Delete document | — | — | yes (with reason) |
| Research proposals | — | propose | propose + approve others' proposals |
| Approved-changes export, audit log | — | — | yes |

## 3. Audit log

- Implemented: the `audit_events` table (migration `b81e4c2d9a10`) records sign-ins (success/failure), research exports, proposals and
  approvals, Excel imports, and document access. Only an administrator can read it (`GET /api/staff/audit`).
- Still to do before real data: a 12-month retention job for `audit_events`, and alerting on repeated denials.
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
