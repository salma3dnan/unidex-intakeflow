# Old cached commit `00eedd2` — what it contains and how to get it removed

Checked on 2026-12-15 by reading the old commit through the GitHub API. The repository has not been deleted and production has not been touched.

## 1. What the old commit contains

Commit `00eedd28f4a25f9f0739790080d03dd55bb32030` imported the government register of private higher-education institutions. That register is the JPT/MOHE public list *Senarai Daftar IPTS*, published at jpt.mohe.gov.my. The commit holds a transcript of it in two files: `research_inputs/jpt_2026-07/register.json` and `data/research/institutions/private_colleges.json`.

| Item | Finding |
|---|---|
| Email addresses in the old commit | 517 unique, all copied from that public government register |
| Still in the current branch, on purpose | 180: institutions' official generic contacts (info@, admission@, registrar@ and similar) |
| Removed from current history by the 15 Dec rewrite | 337 addresses. These are mostly work addresses that look like named staff at those institutions (firstname@institution.edu.my), plus about 35 Gmail, Yahoo and Hotmail addresses that the register lists as institution contacts |
| Passwords, API keys, tokens or credentials | **None** |
| Identity card (NRIC) or passport numbers | **None** found |
| Student data or UNidex customer data | **None** |

**Assessment.** The old commit holds no secret and nothing that is not already published by the Malaysian government. It does hold professional contact details of identifiable people, and some of them use private-looking Gmail or Yahoo addresses. Those details were republished in bulk without a business need. Removing them from history was a reasonable privacy and PDPA precaution. The remaining exposure is **low**, because the same information is still public in the JPT register itself.

## 2. Which GitHub support route to use

GitHub's documentation says that, after a history rewrite, cached commits are purged by contacting **GitHub Support through the support portal (support.github.com)**. The documentation names no specific form and no paid-plan requirement. The request should give:

- the repository;
- the first changed commit(s);
- the number of affected pull requests;
- the *type* of data. Do not include the data itself.

GitHub also says Support **will not remove non-sensitive data**, and that it acts only when the risk cannot be reduced in another way, such as rotating credentials. Because this data is publicly published, **GitHub may decline**.

Steps on GitHub Free, where there is no "sensitive data" category:

1. Sign in as `salma3dnan` and go to https://support.github.com/contact.
2. Choose the closest topic offered, for example a repository or Git topic, or "Something else" / "Other". The exact menu wording varies by account and changes over time.
3. Paste the message below. Do not attach the data.
4. If the form steers you to the Community forum instead of a ticket, do **not** post there, because that forum is public. In that case the remaining options are in §4.

## 3. Message to paste

Subject: Please purge cached views of a rewritten commit containing third-party personal contact details — salma3dnan/unidex-intakeflow

> Hello GitHub Support,
>
> I own the public repository https://github.com/salma3dnan/unidex-intakeflow.
>
> On 15 December 2026 I rewrote the history of branch `upgrade/m11` with git-filter-repo. The aim was to remove personal contact details (work and private email addresses) of about 340 staff members at third-party institutions. They had been copied by mistake from a public register. No credentials or secrets are involved, so rotating anything does not apply. The rewrite was force-pushed, and no branch or tag references the old commits any more.
>
> First changed commit (still viewable by SHA): `00eedd28f4a25f9f0739790080d03dd55bb32030`
> Affected pull requests: 0 (the repository has no pull requests). Forks: none known. LFS objects: none.
>
> I would be grateful if you could remove the cached views of this commit and the commits that follow it on the old history, and run garbage collection on the repository. The data concerns people who did not consent to its republication, and I want to meet my obligations under Malaysia's Personal Data Protection Act 2010.
>
> Thank you,
> Salma Adnan

## 4. If GitHub declines or offers no ticket

- **Option A (recommended): accept the residual risk.** The commit is reachable only by someone who already knows its full SHA. No page or branch links to it, and the data is public at the source anyway. Record this decision.
- **Option B:** make the repository private. Cached commits are then visible only to collaborators. This changes visibility only and deletes nothing. It would also stop the public README from being visible, which is your decision.
- **Option C (not recommended, and you have said not to):** delete and recreate the repository. This is the only way to purge the cache without Support.

## 5. Related finding in the current files (no action taken)

The current `research_inputs/jpt_2026-07/register.json` still lists the 180 generic institution emails and about 26 mobile-style phone numbers. The register gives those numbers as institution contact lines. All of them are published by JPT. The public site shows only institution-level contacts. If you prefer, the raw transcript can be removed from the repository and kept outside GitHub; the published directory does not need it.
