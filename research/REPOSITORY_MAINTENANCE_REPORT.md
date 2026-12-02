# Repository Maintenance Report

**Date:** 2026-12-02  
**Local HEAD:** `3e180d3`  
**Remote HEAD (`origin/main`):** `3e180d3`  
**Branch:** `main` (tracking `origin/main`)

## 1. Actions performed

1. Audited local vs remote GitHub state (`research/GITHUB_REPOSITORY_AUDIT.md`).
2. Verified all five protected corpus SHA-256 values — unchanged.
3. Added `.gitignore` exclusions for firmware dumps (`DUMPS/`, `*.MPC`, `VX1100`, `VX1100_2`, `VX1100_burnt`).
4. Rewrote `README.md` as a professional landing page.
5. Added `.github/workflows/tests.yml` (Windows, `unittest discover`).
6. Set repository description and topics via `gh repo edit`.
7. Renamed local branch `master` → `main` and set upstream tracking.
8. **Rewrote public history (approved)** to purge the 5 firmware dump blobs and flatten the `YEFL/` subtree to the repository root; force-pushed `main`.
9. Purged dump blobs from the local object database (`reflog expire` + `gc --prune=now`); verified all 5 blob SHAs are gone.
10. Updated `research/GITHUB_REPOSITORY_AUDIT.md` to reflect the rename and remediation.

## 2. Destructive operation summary

- **Before:** remote `main` = `39352fa` (contained 5 dump files at root + `YEFL/` subtree; history included `7c2026e` "Initial commit: add dump files").
- **After:** remote `main` = `3e180d3` (project at root, no dump files, no subtree wrapper).
- **Method:** force-push of local `master` (clean history, never contained dumps) to `origin/main` (`--force-with-lease`).
- **Result:** forced update `39352fa...3e180d3`. Remote root now lists the project files directly; the 5 dump files are absent.
- **Blob purge (local):** all 5 dump blob SHAs verified absent after `gc --prune=now`.
- **Remote-side GC:** GitHub will garbage-collect unreachable objects on its own schedule; blobs are no longer reachable from any ref/tag/branch.

## 3. Verification results

| Check | Result |
| --- | --- |
| `python -m unittest discover -s tests` | **50 tests, OK** |
| SQLite `quick_check` | `ok` |
| Protected corpus hashes (5 files) | **all unchanged** |
| Firmware dumps tracked in repo | **none** |
| `git status` (worktree) | clean |
| `HEAD` == `origin/main` | `3e180d3` == `3e180d3` |
| Dump blob SHAs in local object db | all 5 purged |

## 4. Repository state

- Branch: `main` (tracking `origin/main`)
- HEAD / origin/main: `3e180d3`
- No tags, no releases, no issues, no PRs.
- Description and topics set.
- CI workflow: `.github/workflows/tests.yml`.

## 5. Unresolved issues

1. **Remote-side blob retention.** GitHub may retain the dump blobs in unreachable object storage until its garbage collection runs. They are no longer reachable from any ref, but direct SHA access could theoretically persist briefly. No further action is available client-side.
2. **No license.** Licensing intent is unknown; not added (do not invent terms).
3. **Native emulation** remains blocked (prerequisites unverified).
4. **Memory map** remains incomplete (`CANDIDATE`).
5. **Exact MCU** remains unknown.

## 6. Next active task

Implement the `maps` command group for versioned memory-map hypotheses. See `NEXT_TASK.md`.
