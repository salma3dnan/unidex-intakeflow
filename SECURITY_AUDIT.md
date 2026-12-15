# Security audit — UNidex M11 (branch `upgrade/m11`)

Date: 2026-12-15 · Scope: application code, configuration, dependencies, Git history, staging deployment configuration.
Method: code review and automated tests that run in CI-equivalent conditions locally (SQLite and PostgreSQL 16). No external penetration test has been done; that is listed as an owner action before production.

Status key: **Fixed + tested** (a fix exists and an automated test exercises it) · **Control in place** (designed in, tested) · **Open** (not resolved).

## 1. Summary

| Area | Status | Evidence |
|---|---|---|
| Authentication (staff, student) | Control in place | Argon2 hashes; login rate limits; failed/successful logins audited (`audit_events`) — `test_security_m11.py`, `test_accounts.py` |
| Sessions | Control in place | Random server-side tokens; cookie `HttpOnly`, `SameSite=Strict`, `Secure` in production; 8 h lifetime; cleared on account deletion |
| CSRF | Control in place | Per-session CSRF token required on every state-changing staff and student request, plus SameSite=Strict |
| XSS | Control in place | CSP `script-src 'self'` (no inline script); dynamic text set via `textContent`/escape helpers (`h()`, `attr()`, `bdi()`); the six `innerHTML` uses render only escaped or static translation strings |
| SQL injection | Control in place | All queries via SQLAlchemy ORM / bound parameters; no string-built SQL in application code |
| Rate limiting | Control in place | DB-backed limiter on login, enquiry, registration, password reset, verification, admin setup |
| Account enumeration | Fixed + tested | `/password/forgot` always returns 202 with identical body; login errors are generic — `test_accounts.py` |
| Password reset / email verification | Fixed + tested | Tokens random, stored as SHA-256 only, single use, 1 h (reset) expiry, carried in URL fragment (not sent to server logs) |
| Authorisation / RBAC | Control in place | Staff roles (admin / staff) checked server-side; staff see applications only if admin, assigned, or unassigned; research changes need a second reviewer (four-eyes) |
| Cross-student isolation | Fixed + tested | Student endpoints derive the student from the session, never from a request id; tests assert student B gets 404 for student A's application/messages — `test_student_journey.py` |
| First admin creation | Fixed + tested | `/setup` active only while `ADMIN_SETUP_TOKEN` is set **and** no admin exists; constant-time compare; rate-limited; 14+ char password; audited; one-time |
| Demo accounts | Control in place | Production (`APP_ENV=production`) refuses to start with demo passwords configured; staging uses no demo credentials |
| Document uploads | Control in place (disabled) | `DOCUMENT_UPLOADS_ENABLED=false`; endpoints return 503; encrypted (Fernet) storage outside web root; production refuses local disk backend — `test_documents.py` |
| Security headers | Control in place | CSP, nosniff, Referrer-Policy no-referrer, X-Frame-Options, Permissions-Policy, COOP, HSTS when secure cookies; `Cache-Control: no-store` on API/portal pages |
| Staging exposure | Fixed + tested | Staging host sends `X-Robots-Tag: noindex` and `robots.txt: Disallow: /`; private pages excluded from sitemap |
| AI assistant | Control in place | Provider `none` on staging; when enabled, the key is server-side only; no student personal data is sent; answers grounded in the verified dataset only |
| Analytics privacy | Fixed + tested | Admin-only; counts below 3 masked |
| Account deletion / retention | Fixed + tested | Password + typed confirmation; deletes profile, applications, messages, tokens, documents (crypto-shred); `scripts/retention.py` purges outbox, tokens, old audit events |
| Dependencies | Control in place | `pip-audit`: no known vulnerabilities (2026-12-15) |
| Secrets in repository | Control in place | No secrets in the tree; `render.m11-staging.yaml` uses `sync:false` / `generateValue` |
| Git history (personal data) | **Open (owner action)** | History rewritten (343 addresses removed from reachable history). GitHub still caches old commit `00eedd28…` → GitHub Support purge request drafted in `docs/GITHUB_SUPPORT_REQUEST.md` |
| Email delivery | **Open (owner action)** | Messages queue in `email_outbox`; SMTP is off until the owner chooses a provider |
| External penetration test | **Open (owner action)** | Recommended before handling real student data |
| Legal review (PDPA 2010, amended 2024) | **Open (owner action)** | Drafts in `docs/legal/`; need a Malaysian lawyer's review and a named DPO |

## 2. Findings resolved during M11

1. **Personal email addresses in Git history** — rewritten with `git filter-repo`; force-pushed with lease. Remaining cached SHA requires GitHub Support.
2. **Invalid `DATABASE_URL` crashed startup with an opaque error** — now normalised (whitespace, quotes, a pasted `psql ` prefix) and, if still invalid, the log reports only the *shape* (length, scheme present, etc.), never the value. Test: `test_security_m11.py::test_database_url_normalisation`.
3. **Password reset could reveal whether an email exists** — responses made identical. Test in `test_accounts.py`.
4. **Staging site indexable** — noindex header and robots disallow added. Test in `test_security_m11.py`.
5. **Email outbox showed full addresses to staff** — masked; admin-only.

## 3. Residual risks

- Render Free and Neon Free are acceptable for synthetic data only. Free web services sleep and have no SLA.
- Rate limiting is per IP and DB-backed; a distributed attack would need an edge WAF (Cloudflare free plan is an option).
- No malware scanning exists for uploads — one more reason uploads stay disabled.
- `style-src 'unsafe-inline'` remains in the CSP for inline style attributes; low risk because script execution is still restricted to same-origin files.

## 4. How to re-run

```
/home/claude/venv/bin/python -m pytest -q backend/tests                          # SQLite
TEST_PG_URL=postgresql+psycopg://postgres@localhost:55432/m11test pytest -q backend/tests   # PostgreSQL
pip-audit -r backend/requirements.txt
```
