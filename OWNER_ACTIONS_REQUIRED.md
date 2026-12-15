# Owner actions required

These steps need the owner's own accounts, credentials, money, legal authority or approval. Claude cannot do them and has not done them. They are listed in priority order.

## A. Needed to finish staging (free, blocking)

1. **Set `DATABASE_URL` for the M11 staging service.**
   - Neon console → project `my-neon-project` → branch **m11-staging** → Connect. Turn **connection pooling off** and copy the full string, which starts `postgresql://`.
   - Render → service `unidex-intakeflow-m11` → Environment → `DATABASE_URL` → paste only the connection string, with no `psql`, no quotes and no spaces → **Save, rebuild and deploy**.
   - Current state: the value saved there is 6 characters long, which is a placeholder, so the service cannot start (HTTP 503).
2. **Create the first administrator.** Do this after the deploy is live.
   - Copy `ADMIN_SETUP_TOKEN` from Render → Environment.
   - Open `https://unidex-intakeflow-m11.onrender.com/setup` and enter the token, a username and a strong password of 14 or more characters.
   - Then **delete `ADMIN_SETUP_TOKEN`** from Render and save.
3. **Confirm M10 account ownership.**
   - The existing site `unidex-intakeflow.onrender.com` and its database are not in the Render workspace or the Neon project I was given.
   - Please confirm which Render and Neon login owns them. They have not been touched.

## B. Privacy and legal (free or low cost, required before real student data)

4. **GitHub Support purge** of the cached pre-rewrite commit (`00eedd28…`). Submit the text in `docs/GITHUB_SUPPORT_REQUEST.md` at support.github.com from the repository owner's account.
5. **Legal review** of `docs/legal/PRIVACY_POLICY_DRAFT.md` and `docs/legal/TERMS_OF_SERVICE_DRAFT.md`. A Malaysian lawyer should check them against PDPA 2010 as amended in 2024. Then:
   - fill in the company registration details;
   - fill in the Data Protection Officer details;
   - add a governing address.
6. **Appoint a Data Protection Officer** and register them as PDPA requires.
7. **Send the MQA data request** in `docs/MQA_DATA_REQUEST_EMAIL.md` from unidexadmissions@gmail.com.

## C. Production decisions (paid — nothing has been bought)

8. **Choose production hosting.** See `PRODUCTION_DEPLOYMENT_GUIDE.md`. The recommended minimum is about USD 30–35/month: Render Starter plus Neon Launch. Approve before anything is activated.
9. **Domain.** Buy or choose a domain (for example `unidex.my`), then add DNS records for Render and for email.
10. **Email provider** for verification, password-reset and status emails. Choose an SMTP provider and verify the domain with SPF, DKIM and DMARC. Set `MAIL_BACKEND=smtp`, `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD` and `MAIL_FROM` in Render. Only the owner should paste credentials.
11. **External penetration test**, or at least an independent review, before real student data is accepted.
12. **Document uploads** stay disabled. Enabling them later needs:
    - private object storage, for example S3-compatible;
    - a malware scanner;
    - legal sign-off.

## D. Approvals

13. Approve or reject `PRODUCTION_READINESS_REPORT.md`.
14. Approve merging `upgrade/m11` into `main`. Until then `main` stays at `e31e219`.
15. Approve public launch. Until then staging stays `noindex` and invitation-only.
