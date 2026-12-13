# M09 — Account onboarding: security and truthfulness

## Workflow delivered

1. `/` UNidex entry and logo/mascot from provided pack.
2. `/register` minimal name, email contact, service interest, password, **demo invitation code**.
3. Account creation inserts a `student_accounts` row with `case_id=NULL`, `registration_state=pending_review`, `contact_verified=false`. No `cases` or applications are created.
4. `/login` handles staff and student credentials via one server endpoint and sets **one relevant role cookie**; the other role cookie is cleared.
5. `/student` shows the safe pending-onboarding state for unlinked accounts, with no published data or real application promises. Existing linked students retain their explicitly published updates.
6. Admin-only (`role=admin` + CSRF + positive attestation and note) `POST /api/staff/student-accounts/{id}/link` can link a pending account to one case. Foreign-key and unique constraints, transactional write, and append-only `student_account_links` audit apply. This action requires **independent real-world identity validation**; the prototype does not prove identity itself.

## Explicit limitations — NOT production ready

- Only local demo mode permits new registration (seed_demo and `ENABLE_DEMO_REGISTRATION`); a demonstration invitation code (`<shared demo code — removed in M10>`) is shown on the form. This is **not secure identity verification**, is not suitable for live use, and is intentionally disabled for non-demo instances.
- Email ownership is not verified; no verification email is sent, and no messaging integrations exist. Contact field is unverified.
- Rate limiting is process-local (eight requests per five minutes per IP), **not** distributed; reverse-proxy, server-side abuse monitoring, persistent rate limits, deliverability, CAPTCHA policy, identity verification and credential recovery must be designed before public deployment.
- `SESSION_SECRET` defaults to an ephemeral development-only value; real deployment requires secret management, HTTPS, secure cookies and audited session strategy.
- Registration is username=email and password hash via Argon2. Duplicate email gives a generic error but a distinct 409 status; production should evaluate privacy-safe anti-enumeration behavior.
- Staff linking is not presented as a public UI affordance. It is a guarded administration API for **authorized staff after out-of-band proof**, pending client policy and customer requirements validation.
- Student data remains synthetic; never paste real email, passport or transcript information into this demo.

## Migration

Revision `f90a2109c001` runs after `d81a730fa2b5`; it makes `student_accounts.case_id` nullable without deleting linked rows, adds service/registration metadata, and creates a one-time linking audit table. The migration refuses destructive downgrade. **Back up existing databases before upgrading** and use an isolated target for acceptance.
