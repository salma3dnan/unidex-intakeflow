# Milestone 01 acceptance criteria

## Vertical slice
- [x] Staff sign-in, signed HttpOnly session cookie, CSRF validation on writes.
- [x] Briefing lists actionable case exceptions with specific evidence and next-action text.
- [x] Case detail shows target intake, owner, document status, tasks, chronological event history.
- [x] Updating a document creates a case event and recalculates alerts.
- [x] Adjacent stage transition requires reason and records prior stage + elapsed days.
- [x] Completing/reopening a follow-up creates a case event and recalculates overdue count.
- [x] Analytics uses persisted facts, transitions and update events; event CSV export exists.
- [x] Admin can view all demo cases; staff limited to assigned cases.
- [x] Repeatable synthetic dataset with normal, blocked, correction and missing-intake examples.
- [x] Backend integration tests (15 passing at final test run).
- [ ] Verified end-to-end browser test with actual user clicks (blocked by browser environment policy).
- [ ] Screenshots from verified running browser (blocked; no fabricated screenshots).
- [ ] React + TypeScript + Vite version (npm registry inaccessible in build environment).
- [ ] PostgreSQL runtime and Docker Compose end-to-end verification (Docker unavailable).
- [ ] Customer requirements approval, usability research, security hardening, production readiness.

## Demonstrable workflow with synthetic sample IF-0001
1. Sign in as demo.admin and open Today's Briefing.
2. Open Maya Noor, IF-0001.
3. Read evidence-linked alerts for an overdue follow-up and correction request.
4. Set 'Academic transcript' from correction to verified, save.
5. Confirm the correction alert disappears while overdue follow-up remains.
6. Confirm `document_status_changed` appears at the top of case story.
7. Open Evidence Ledger and export the event CSV; observe the new transition fact.
8. Optionally mark the task complete and see overdue briefing count recalculate.

The demo is not evidence of operational benefit or customer acceptance.
