# Production deployment guide

The current setup is suitable for staging only. Production needs owner approval and paid plans, and nothing has been activated. Prices were checked on 2026-12-15 from the providers' public pages. Confirm them again before you buy.

## 1. Environments

| Environment | Branch | Web | Database | Data | Status |
|---|---|---|---|---|---|
| M10 (existing) | `main` @ e31e219 | unidex-intakeflow.onrender.com | owner's other Neon account | synthetic | untouched |
| M11 staging | `upgrade/m11` | unidex-intakeflow-m11.onrender.com (Render Free, Singapore) | Neon `my-neon-project` / branch `m11-staging` (Free) | synthetic only | waiting for `DATABASE_URL` |
| Production | `main` after approval | custom domain on a paid Render instance | Neon Launch (separate project) | real | not created |

Keep production in a **separate Neon project**, not just a separate branch. Give it its own credentials and its own Render service.

## 2. Recommended production stack and monthly cost

| Item | Choice | Approx. cost (USD/month) | Notes |
|---|---|---|---|
| Web service | Render **Starter** (0.5 CPU, 512 MB), Singapore | 7 | Always on, with no cold starts. Move to Standard ($25) if response times are slow. |
| Database | Neon **Launch** | ~5–20 | Billed at $0.106 per CU-hour, $0.35 per GB-month of storage and $0.20 per GB-month of restore history. A 0.25 CU compute running 24/7 is about $19; scale-to-zero lowers this. Instant restore covers up to 7 days. |
| Domain | `.my` or `.com` | ~1–5 (annual fee ÷ 12) | Price depends on the registrar. |
| Transactional email | SMTP provider with a free tier | 0 at low volume | Domain must be verified with SPF, DKIM and DMARC. |
| Monitoring | Render logs plus a free uptime check (e.g. UptimeRobot free) | 0 | Use `/api/ready` as the health URL. |
| Edge / WAF (optional) | Cloudflare Free | 0 | DNS, DDoS protection and caching for static assets. |
| **Total** | | **≈ 15–35** | Excludes the legal review and the penetration test. |

Free staging: Render Free (750 instance-hours per month; sleeps after 15 minutes idle) and Neon Free. Do **not** use Render Free Postgres, because it expires after 30 days.

## 3. First production deploy

1. Owner creates the Neon production project, keeps pooling off for migrations, and turns on Launch-plan restore.
2. Owner creates the Render service from `render.m11-staging.yaml`, renamed and changed as follows:
   - `STAGING_NOTICE=false`
   - `ENABLE_INVITATION_REGISTRATION` as decided
   - `plan: starter`
   - `branch: main`
3. Owner pastes these values in Render:
   - `DATABASE_URL`
   - SMTP variables
   - `ADMIN_SETUP_TOKEN` (temporary)
   - `SESSION_SECRET` (generated)
4. Deploy. The container runs `alembic upgrade head` before it starts. Then check:
   - `/api/ready` returns 200;
   - the log shows the revision `d5e2b7c1a903`.
5. Create the admin via `/setup`, then delete `ADMIN_SETUP_TOKEN`.
6. Add the custom domain in Render and the DNS records at the registrar. HTTPS is issued automatically.
7. Run the smoke tests in `USER_ACCEPTANCE_TEST_PLAN.md` §1.

## 4. Backups and restore

- Neon Launch offers point-in-time restore for up to 7 days.
- Before every migration, create a Neon branch named `pre-<revision>` as a snapshot.
- Weekly logical backup: run `pg_dump --format=custom` from a trusted machine and store it encrypted off-platform.
- Restore drill, once a quarter:
  1. Restore into a new branch.
  2. Point a staging service at it.
  3. Run `deploy/m11/verify.sql`.

## 5. Deploy and rollback

- Deploy: merge to `main`, then use Manual Deploy in Render (`autoDeploy` is off).
- **Code rollback:** in Render → Deploys, choose the previous deploy → *Rollback*.
- **Schema rollback:**
  - `alembic downgrade <previous>` if the migration is reversible. The M11 migrations are reversible, and this was rehearsed: see `deploy/m11/REHEARSAL_RESULT.md`.
  - Otherwise, restore the `pre-<revision>` Neon branch.
- Rehearse every migration first on a Neon branch copied from production.

## 6. Secrets

Secrets live only in Render's environment variables:

- `DATABASE_URL`
- `SESSION_SECRET`
- `ADMIN_SETUP_TOKEN`
- SMTP credentials
- `ANTHROPIC_API_KEY` (only if the assistant is enabled)
- the document encryption key (only if uploads are ever enabled)

Never commit them. Rotate them if anyone leaves the project.

## 7. Monitoring

- Render: logs and email alerts on deploy failure.
- Uptime check on `/api/ready` every 5 minutes.
- Review `audit_events` weekly for failed logins and admin actions.
- Run `scripts/retention.py` daily, as a Render cron job (minimum $1/month) or manually.
