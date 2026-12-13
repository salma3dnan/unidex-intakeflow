# Security — UNidex × IntakeFlow (M10)

## Reporting a vulnerability

Please do not open a public issue. Contact the repository owner privately through GitHub
(<https://github.com/salma3dnan>) with steps to reproduce. Do not test against any deployment you do not own.

## Security model

| Area | Implementation |
|---|---|
| Authentication | Argon2 password hashes; one sign-in endpoint for staff and students; signed, time-limited (8 h) session cookies, `HttpOnly`, `SameSite=Strict`, `Secure` when `COOKIE_SECURE=true` (forced in production). Staff and student sessions use separate cookies and signing salts. |
| Authorisation | Staff routes require a staff session; non-admin staff see only their assigned cases; admin-only: account linking, invitations, enquiry deletion, assigning colleagues. Student routes return only the student's own **published** snapshot; a case id in the URL cannot widen scope. |
| CSRF | Every state-changing staff or student request needs the session's CSRF token in `X-CSRF-Token`; cross-origin `Origin` headers are rejected. The public enquiry endpoint accepts no cookies-based authority. |
| Registration | Only with a **personal invitation**: random 16-character code, stored as an HMAC-SHA256 hash, bound to one email, single use, 7-day expiry, revocable, reissue revokes the previous code. A shared code is possible only in demo mode and only if explicitly configured. New accounts are never linked to a case automatically. |
| Rate limiting | Database-backed (works across several app processes): failed sign-ins per account (10/15 min) and per address (40/15 min), registration (8/5 min per address), enquiries (6/h per address, 3/day per email). Identifiers are stored only as keyed hashes. |
| Headers | Content-Security-Policy (`default-src 'self'`, no inline scripts, `frame-ancestors 'self'`, `object-src 'none'`), `X-Frame-Options: SAMEORIGIN`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `Permissions-Policy`, `Cross-Origin-Opener-Policy`, HSTS when cookies are Secure, `Cache-Control: no-store` on API and account pages, `X-Request-ID`. |
| Hosts / CORS | `TrustedHostMiddleware` with `ALLOWED_HOSTS` (required in production). No CORS is enabled: the API is same-origin only. |
| Input handling | Pydantic validation with length limits, control-character rejection, enum whitelists; catalogue slugs validated against the catalogue; static files served from fixed folders with a filename whitelist (no path traversal). All dynamic browser rendering uses `textContent`, never server HTML. |
| Errors and logging | Unhandled errors return a generic message with a request id; details go to the server log. Audit log lines for failed sign-ins, rate limiting, enquiry creation/deletion, invitations and registrations contain no passwords or message bodies. |
| Privacy | Minimal enquiry fields; explicit consent timestamp; honeypot instead of tracking; **no document uploads**; retention job deletes closed enquiries after 12 months by default; admin erasure writes a deletion-log entry without personal data. |
| Configuration | No secret has a default. `APP_ENV=production` refuses to start with a missing/short/placeholder `SESSION_SECRET`, demo mode, a shared demo code, insecure cookies, no `ALLOWED_HOSTS`, or SQLite. Demo passwords come from the environment or are randomly generated. |
| Container | Non-root user, no build tools at runtime, health check on `/api/ready`, migrations run explicitly before start-up. |

## M10 security audit (13 December 2026)

What was checked, with the actual results:

| Check | Result |
|---|---|
| Automated security tests (`backend/tests/test_m10_security.py`, `test_m10_public.py`) | Production guards (8 unsafe configurations refused), demo off by default, no default passwords, headers on pages and API, sign-in throttling shared in the database, registration throttling, enquiry limits, static path traversal (5 attack paths → 404), generic error messages, CSRF and cross-origin rejection, role separation, invitation hashing / single use / email binding / expiry / revocation, erasure without personal data. All pass. |
| Browser checks | Student session refused on staff APIs (401); CSP blocked an injected inline script (observed when the accessibility tool first ran). |
| Static analysis — bandit 1.9 (`backend/intakeflow`) | 0 high, 0 medium, 1 low: an `assert` in the M09 BI exporter (a sanity check in an offline export script, not on a request path). Two similar `assert`s in the new catalogue loader were replaced with explicit errors. |
| Dependency audit — pip-audit (`backend/requirements.txt`) | No known vulnerabilities at the time of the audit. |
| Secret scan — `scripts/check_no_secrets.py` over all tracked files | 0 findings after removing M09 demo passwords, the shared code and local Windows paths from code, tests and the archived docs. |
| Git history | The M10 repository history starts from a sanitised M09 baseline commit; M09 itself was never under Git, so no earlier history exists that could leak secrets. |

### Issues found and fixed in M10

1. **Demo data and known passwords in any deployment** (M09: `create_app()` seeded demo accounts by default, with passwords defaulting to values printed in the README). Fixed: demo mode is opt-in, refused in production, and has no default passwords.
2. **Shared invitation code with a default value shown on the registration form.** Fixed: personal, hashed, single-use invitations; the shared code requires explicit configuration in demo mode only.
3. **Demo credentials displayed on the sign-in page.** Removed.
4. **No sign-in throttling; registration throttling held in process memory.** Fixed with database-backed limits.
5. **Missing security headers (CSP, frame protection, HSTS, Permissions-Policy).** Added.
6. **Third-party font requests to Google** (privacy, CSP). Fonts are now self-hosted.
7. **Ephemeral session secret silently accepted in any environment.** Production now refuses to start without a strong secret.
8. **Health endpoint disclosed environment details.** Production returns only `{"status":"ok"}`; `/api/ready` checks the database.

### Residual risks and what is still needed

- **Email verification and delivery** are not implemented: staff deliver invitation codes manually. Add a transactional email provider before scaling.
- **Password reset and MFA for staff** are not implemented. Recommended before production: MFA for staff accounts, an admin-assisted or emailed reset flow.
- **Session revocation**: signed cookies cannot be revoked individually before they expire (8 h); rotating `SESSION_SECRET` signs everyone out.
- **Abuse protection** relies on rate limits and a honeypot; a public launch may need a CAPTCHA or WAF in front of `/api/public/enquiries`.
- **Backups and encryption at rest** depend on the hosting provider (see DEPLOYMENT.md).
- **Independent review**: this audit was done by the same engineer who wrote the code. An independent penetration test is recommended before handling real student data.
