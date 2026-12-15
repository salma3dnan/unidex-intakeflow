# GitHub Support request — remove cached commit with personal data (ready to send)

**Where:** https://support.github.com/contact → "Removing sensitive data" (sign in as `salma3dnan`, the repository owner).

**Subject:** Request to purge cached views of a rewritten commit containing personal email addresses — salma3dnan/unidex-intakeflow

**Message:**

Hello GitHub Support,

I own the public repository https://github.com/salma3dnan/unidex-intakeflow.

On 15 December 2026 I rewrote the history of the branch `upgrade/m11` with git filter-repo. The aim was to remove personal email addresses of third-party staff, copied from a public register, that had been committed by mistake.
The rewrite was pushed with `--force-with-lease`. No branch or tag in the repository now references the old commits.

The old commit below can still be opened by its SHA. I would be grateful if you could remove its cached views and run garbage collection on the repository:

- `00eedd28f4a25f9f0739790080d03dd55bb32030`

Other details:
- No pull requests reference this commit; the repository has no pull requests.
- I am not aware of any forks.
- The default branch `main` was not affected.

Thank you,
Salma Adnan

---
Status: **draft, not sent.** Only the repository owner can submit it from their GitHub account.
