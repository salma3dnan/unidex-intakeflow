# Launch checklist

✅ means done and verified, ⏳ means owner action pending, and ❌ means not done.

**Public beta** means staging with invited testers and synthetic data. **Production** means real students.

## Public beta (staging)

| | Item | Status |
|---|---|---|
| 1 | M11 code on `upgrade/m11`, tests 169/169 on SQLite and PostgreSQL | ✅ |
| 2 | Migrations rehearsed with upgrade, rollback and re-upgrade, data preserved | ✅ |
| 3 | Separate Render service + separate Neon branch `m11-staging` | ✅ created |
| 4 | Valid `DATABASE_URL` in Render, then the service starts and `/api/ready` returns 200 | ⏳ owner |
| 5 | First admin via `/setup`, then the `ADMIN_SETUP_TOKEN` is deleted | ⏳ owner (after 4) |
| 6 | Deployed smoke test, AR/EN, desktop/mobile, with screenshots | ❌ blocked by 4 |
| 7 | Staging is noindex, invitation-only, and shows a banner | ✅ (in code; verify after deploy) |
| 8 | Document uploads disabled | ✅ |
| 9 | UAT plan run by owner/testers | ⏳ owner |

## Production

| | Item | Status |
|---|---|---|
| 10 | Owner approves the final acceptance report | ⏳ |
| 11 | Merge `upgrade/m11` → `main` (only after 10) | ⏳ |
| 12 | Paid hosting chosen and activated by owner (Render Starter + Neon Launch, ≈ USD 15–35/month) | ⏳ |
| 13 | Separate production Neon project with point-in-time restore | ⏳ |
| 14 | Domain + HTTPS + DNS | ⏳ |
| 15 | SMTP provider with SPF/DKIM/DMARC, plus a real email test | ⏳ |
| 16 | Legal review of the privacy policy and terms, then publish the final versions | ⏳ |
| 17 | Data Protection Officer named | ⏳ |
| 18 | GitHub Support purge of the cached commit | ⏳ |
| 19 | External security review or penetration test | ⏳ |
| 20 | Backup restore drill on production | ❌ |
| 21 | Uptime monitor on `/api/ready` and failure alerts | ❌ (free; set up after 12) |
| 22 | Retention job scheduled | ❌ (after 12) |
| 23 | Remove the staging banner, `STAGING_NOTICE=false`, sitemap/robots allow indexing | ❌ (at launch) |
| 24 | Data coverage acceptable to the owner (currently 7 institutions with programme data) | ⏳ owner decision |
