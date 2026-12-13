# Deployment — UNidex × IntakeFlow (M10)

**Status: not deployed.** No staging or production environment exists yet. This guide lists exactly what is needed.
Do not deploy with real student data until the checklist at the end is complete and UNidex has approved it.

## What you need

| Item | Notes |
|---|---|
| Container host | Any platform that runs a Docker image behind HTTPS (e.g. Railway, Render, Fly.io, a VPS with Caddy/Nginx). |
| PostgreSQL 14+ | Managed service recommended, with automated daily backups and point-in-time recovery. |
| Domain + TLS | HTTPS is mandatory: cookies are `Secure` in production. |
| Secrets store | The platform's environment-variable / secret manager. Never commit `.env`. |
| Email (recommended) | Not yet integrated; invitation codes are sent manually by staff. |

## Environment (production)

```
APP_ENV=production
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:5432/DBNAME
SESSION_SECRET=<48+ random characters>
COOKIE_SECURE=true
ALLOWED_HOSTS=www.example.com,example.com
PUBLIC_BASE_URL=https://www.example.com
ENABLE_INVITATION_REGISTRATION=true
DEMO_MODE=false
# leave DEMO_INVITATION_CODE and DEMO_*_PASSWORD unset
```

The app refuses to start if any production rule is broken and prints which one.

## Steps

1. **Staging first.** Create a separate staging service and database. Use `APP_ENV=production` there too, so the same safety rules apply.
2. **Build and run.** The `Dockerfile` installs only runtime dependencies, runs as a non-root user, applies migrations (`alembic upgrade head`) and starts uvicorn with proxy headers on port 8000. Health checks: `/api/health` (process) and `/api/ready` (database).
3. **Create the default case stages and the first administrator** (there is no public sign-up for staff):
   ```bash
   PYTHONPATH=backend DATABASE_URL=... python scripts/bootstrap_admin.py
   ```
   It asks for a username, display name and a 14+ character password (or reads `BOOTSTRAP_ADMIN_*` variables), creates the
   eight default follow-up stages if none exist, and never changes existing records. In the container:
   `docker compose run --rm api python scripts/bootstrap_admin.py`.
   Real cases are then opened from website enquiries (**Enquiries → Open a follow-up case**), a student is invited, and the
   administrator links the student's account to that case after checking identity.
4. **Optional analytics views:** `psql "$DATABASE_URL" -f sql/analytics_views.postgres.sql`.
5. **Retention job:** schedule daily `PYTHONPATH=backend python scripts/retention.py --apply` (dry run without `--apply`).
6. **Verify** on staging: `/api/ready` returns 200; response headers include CSP and HSTS; sign-in throttling returns 429 after repeated failures; the enquiry form works; then run `scripts/m10_browser_acceptance.py` against a **separate disposable demo** instance, never against staging or production data.
7. **Production:** repeat with a new database and new secrets after UNidex sign-off.

## Upgrading an existing M09 database

1. Back up the database (`pg_dump` / copy the SQLite file) and keep the backup offline.
2. Run the upgrade on a **copy** first: `alembic upgrade head` applies `a7c3e1d2b410`, which only adds tables.
3. Check row counts before and after (M10 QA did this on the M09 demo: 7 cases, 28 events, 3 accounts, 2 publications and 2 audit records preserved).
4. M09 demo databases contain demo accounts with M09's published passwords. **Never expose an upgraded demo database publicly.**

## Backup and recovery

- Daily automated backups with at least 14 days retention, plus a manual backup before each migration.
- Test a restore into staging every quarter.
- `SESSION_SECRET` rotation signs everyone out and invalidates unused invitations; store it in the secret manager with change history.

## Pre-launch checklist

- [ ] UNidex approves the content, privacy notice and data-retention period.
- [ ] HTTPS, `APP_ENV=production`, PostgreSQL with backups, secrets in a secret manager.
- [ ] Staff accounts created individually; MFA or at least strong unique passwords for staff.
- [ ] Email process for invitation codes agreed (manual or a provider).
- [ ] Retention job scheduled; monitoring/alerting on `/api/ready` and 5xx rates.
- [ ] Staging acceptance passed; independent security review completed.
