# Security & privacy boundaries — prototype only

- Demo data contains **fictional** student aliases, institutions and programs; seeded accounts are demonstration identities. No real passport, phone, email, transcript, visa or payment record is included.
- Local login uses Argon2 password hashing; signed, time-limited HttpOnly SameSite=strict session cookie. Session signing key is random per startup unless configured (development-only fallback). Writes require CSRF token and reject cross-origin `Origin` headers. No cross-origin CORS configured.
- Admin can access all cases; staff can only read/change assigned cases; event export respects staff visibility.
- API has no document upload or messaging/email integration. Logs do not intentionally capture document contents.
- Sensitive files and `.env` excluded from Git by `.gitignore`; GitHub publication is withheld.

## Known security limitations
- No rate limiting/account lockout, no MFA/SSO, no centralized audit monitoring, no session revocation server-side, no account administration, no secrets vault, no tested TLS deployment.
- Docker demo binds to loopback, `COOKIE_SECURE=false`; must switch to HTTPS and secure cookies before any network deployment.
- Authorization is simple assignment-based; real tenancy isolation, consent, deletion rights, retention policy and institutional data-sharing agreements are **undecided**.
- Audit log is append-only by API convention, not database-enforced tamper protection. A privileged database user could change history.
- No file-upload handling, malware scanning, encryption-at-rest policy or data residency review.
- Avoid any production use or real student data until a formal security/privacy review and client approval.

## Milestone 02 additions — demo boundaries

- All `/api/*` replies now specify `Cache-Control: no-store`; basic `nosniff` and no-referrer headers are set.
- Cross-case ID tampering for staff and nested resource IDs is directly regression-tested. Both CSV and analytical queues use the caller's permitted cases.
- Document correction reasons are checked in the API and via an additive relational constraint. Stage reasons are stripped and length-checked.
- Case changes and history share one SQLAlchemy transaction. Three injected failure tests prove rollback for document, stage and task changes in SQLite.
- PostgreSQL write routes request a row lock on the parent case; semantics have not been tested against a live PostgreSQL server. SQLite demo mode has no equivalent lock guarantee.
- Case/event timestamps remain UTC-naive under the demo contract; changing to timezone-aware database types and backfilling old records needs a separately reviewed migration.
- **Not production-ready:** default demo credentials, lack of brute-force controls, no user provisioning or revocable server-side sessions, no audit-log tamper resistance at DB level, and no established student-data retention/consent policy. Local loopback only until security review and real client authorization.


## M04 student publication isolation

Student credentials, cookies, authorization and published DTOs are separate from staff data. Explicit publication rows and approved milestones are the only student API data; an unpublished or cross-student direct case query returns 404. Internal staff changes are not automatically disclosed. These are synthetic examples; this is not production auth or authorization certification. See [M04 student privacy](M04_STUDENT_PRIVACY.md).
