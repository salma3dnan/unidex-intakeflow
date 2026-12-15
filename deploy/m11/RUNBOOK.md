# M11 separate staging — deployment runbook

Target: a **new** Render Free service `unidex-intakeflow-m11` (branch `upgrade/m11`, Blueprint `render.m11-staging.yaml`) with
its own Neon database **branch** `m11-staging`. The M10 service, its Neon primary branch and `main` are never changed.

1. **Verify target:** Neon project `unidex-m10-staging` (aws-ap-southeast-1). Record the primary branch name and alembic version
   (`verify.sql`; expected `a7c3e1d2b410`).
2. **Backup:** in Neon take a manual *snapshot* of the primary branch (Free plan: 1 manual snapshot) and note its time.
   The instant-restore window on Free is 6 hours; the snapshot is the recoverable backup.
3. **Migration test branch:** create branch `m11-migration-test` from primary. In its SQL editor:
   `verify.sql` → `upgrade_to_c93f1a7e5b22.sql` → `verify.sql` (existing counts unchanged; version `c93f1a7e5b22`)
   → `downgrade_to_a7c3e1d2b410.sql` (rollback) → `verify.sql` (back to `a7c3e1d2b410`, counts unchanged)
   → `upgrade_to_c93f1a7e5b22.sql` again. Then delete the test branch.
4. **Staging branch:** create branch `m11-staging` from primary. Copy its *direct* connection string.
5. **Render:** New → Blueprint → repo `salma3dnan/unidex-intakeflow`, branch `upgrade/m11`, Blueprint path `render.m11-staging.yaml`.
   Paste the `m11-staging` connection string into `DATABASE_URL`. The container runs `alembic upgrade head` on start (only on that branch).
6. **Smoke test:** `/api/ready`, `/`, `/programmes`, `/directory`, `/staff` sign-in, `/student`.
7. **Rollback:** point the Render service at nothing / suspend it; delete branch `m11-staging`. The M10 primary branch is untouched.
   If the primary branch were ever changed by mistake, restore it from the snapshot in step 2.
