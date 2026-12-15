# Branch history privacy cleanup — `upgrade/m11` (2026-12-15)

Authorized by the owner on 2026-12-15.

- **Why:** commit `00eedd2` (private HEI import) contained a register transcript with 343 email addresses of named
  institution staff. Commit `716f1d0` removed them from the files, but they stayed in branch history.
- **Method:** `git filter-repo --replace-text` over `e31e219..upgrade/m11` only (17 commits). Each address was replaced
  with `[personal email removed]`. `main` (`e31e219`) and everything before it was not touched.
- **Push:** `git push --force-with-lease=upgrade/m11:771548b` → `771548b…2017601`. Verified beforehand that the remote head was `771548b`.
- **Verification:**
  - The tip tree is identical before and after (`223016365e7d…`), so no project change was lost.
  - `e31e219` is still an ancestor of the branch.
  - `git grep` finds 0 of the 343 addresses in any commit reachable from `upgrade/m11`.
  - `main` on GitHub is still `e31e219`.
- **Still to clean (needs the owner or GitHub Support):** GitHub keeps unreachable commits cached. The old SHA
  `00eedd28f4a25f9f0739790080d03dd55bb32030` still opens through the API or a direct URL. To purge it, open a GitHub
  Support request ("Remove cached views / sensitive data") for repository `salma3dnan/unidex-intakeflow` and list
  that SHA. No pull requests or forks reference it (0 pull requests at the time of cleanup).
- **Local clones made before this date** must be re-cloned or hard-reset to `origin/upgrade/m11`. Do not push old
  local branches.
