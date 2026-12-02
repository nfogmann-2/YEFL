# GitHub Repository Audit

**Date:** 2026-12-02  
**Auditor:** autonomous YEFL lead developer  
**Local repository:** `C:\Users\NFogmann\Documents\YEFL`  
**Remote repository:** `https://github.com/nfogmann-2/YEFL`  
**Protected corpus:** `C:\Users\NFogmann\Documents\DUMPS` (read-only, unchanged)

---

## 1. Executive summary

The GitHub repository is **public** and contains the five original firmware dumps in its root directory, committed in a dedicated initial commit (`7c2026e`). Those files are byte-identical to the protected local corpus. This is the most serious finding and must be resolved before any further public synchronization.

The remote project tree is also nested under `YEFL/` (a git-subtree artifact) rather than at the repository root, and the remote is two commits behind the local `master` branch. There are no issues, pull requests, tags, or releases.

The local working copy was on `master` at `58e7e88` with a clean worktree during this audit; it was subsequently renamed to `main` to align with the remote default branch. No remote was configured locally until this audit; `origin` now points to the GitHub repository and `origin/main` (`39352fa`) was fetched.

---

## 2. Local repository state

| Item | Value |
| --- | --- |
| Branch | `master` |
| HEAD | `58e7e88` ("Record decoder-completion commit in session state") |
| Remote | none configured originally; `origin` added during this audit (`origin/main` = `39352fa`) |
| Worktree | clean (no uncommitted or untracked files) |
| Stashes | none |
| Tags | none |
| Local commits | 14 (from `b0dfd09` through `58e7e88`) |

Local commit chain:

```
58e7e88 Record decoder-completion commit in session state
8bcda4a Extend decoder to remaining ALU/memory/control instructions (98.4% coverage)
f726aef Record decoder-extension commit in session state
5837676 Extend M32R decoder to ADDI, CMP, CMPI and branch family
dc4e92a Record body-comparison commit in session state
507fee4 Compare 6BU and 6D3 code bodies outside the shared prefix
8766fa3 Record decoder cross-check commit in session state
710e40a Cross-check M32R decoder against documented encodings
4112600 Correlate Sport.MPC as M32R and record identifier evidence
6841436 Recover session state and document firmware identifier evidence
7412509 Correlate M32R evidence and document guarded Ghidra experiments
4a75ee8 Update status with initial commit
b0dfd09 Implement YEFL Phase 0 corpus, analysis, CLI, tests and reports
```

All requested historical identifiers (`710e40a`, `5837676`, `507fee4`, `f726aef`) are present locally and on the remote (except `5837676`/`f726aef` are present on the remote; `8bcda4a`/`58e7e88` are local-only).

---

## 3. Remote repository state

| Item | Value |
| --- | --- |
| Owner / name | `nfogmann-2 / YEFL` |
| Visibility | **PUBLIC** |
| Default branch | `main` |
| HEAD | `39352fa` ("Add 'YEFL/' from commit 'f726aef...'") |
| Created | 2026-12-02T13:22:55Z |
| Pushed | 2026-12-02T13:25:26Z |
| Issues | 0 |
| Pull requests | 0 |
| Tags | 0 |
| Releases | 0 |
| Wiki | disabled |
| Description | (empty) |
| Topics | (none) |

Remote commit chain (13 commits):

```
39352fa Add 'YEFL/' from commit 'f726aef7b2ebec9e8057335d289d77122acf26c1'   (subtree merge)
7c2026e Initial commit: add dump files
f726aef Record decoder-extension commit in session state
5837676 Extend M32R decoder to ADDI, CMP, CMPI and branch family
dc4e92a Record body-comparison commit in session state
507fee4 Compare 6BU and 6D3 code bodies outside the shared prefix
8766fa3 Record decoder cross-check commit in session state
710e40a Cross-check M32R decoder against documented encodings
4112600 Correlate Sport.MPC as M32R and record identifier evidence
6841436 Recover session state and document firmware identifier evidence
7412509 Correlate M32R evidence and document guarded Ghidra experiments
4a75ee8 Update status with initial commit
b0dfd09 Implement YEFL Phase 0 corpus, analysis, CLI, tests and reports
```

The remote is **2 commits behind** the local `master` (missing `8bcda4a` and `58e7e88`).

---

## 4. Critical finding: publicly exposed firmware dumps

The remote repository root contains five original firmware files, committed in `7c2026e` ("Initial commit: add dump files"):

| Remote file | Remote blob SHA | SHA-256 | Matches local corpus |
| --- | --- | --- | --- |
| `Sport.MPC` | `f9d2da85...` | `5675CD81...A70DC` | yes |
| `VX1100` | `d17dd5b7...` | `F1CE8FA1...85E131` | yes |
| `VX1100.MPC` | `5ec13a41...` | `F1ABD4C9...D0929` | yes |
| `VX1100_2` | `3a58e94d...` | `64B75BCF...D6C50` | yes |
| `VX1100_burnt` | `5ec13a41...` | `F1ABD4C9...D0929` | yes (identical to `VX1100.MPC`) |

All five are byte-identical to the protected local corpus. `VX1100.MPC` and `VX1100_burnt` share one blob (`5ec13a41...`), confirming the documented duplicate.

They appear in exactly one commit (`7c2026e`) and are inherited by `main` through the subtree merge (`39352fa`). They are therefore present in the public commit history and reachable from the default branch.

**Severity:** high. Original firmware dumps are proprietary research inputs and must not be publicly distributed without authorization.

No other large binary artifacts were found in the remote `YEFL/` tree beyond small synthetic fixtures (`synthetic_firmware/`).

---

## 5. Structural discrepancy: `YEFL/` nesting

The remote stores the entire project under a `YEFL/` subdirectory (a git-subtree artifact), with the firmware dumps at the repository root. The local project stores the project at its own root and keeps the firmware in a separate, read-only `DUMPS` directory.

Consequences:

- Remote and local trees are not directly comparable.
- The remote exposes firmware at the root while the code is nested.
- Imports and paths differ (`YEFL/yefl/...` vs `yefl/...`).

The local layout matches the suggested professional structure in the task brief (`yefl/`, `tools/`, `tests/`, `research/`, ... at the root). The remote's nesting is an artifact of the subtree import and should be flattened during cleanup.

---

## 6. Documentation assessment

The remote `YEFL/` tree contains the full documentation set (AGENTS, README, PROJECT_STATUS, NEXT_TASK, DECISIONS, KNOWN_ISSUES, RESEARCH_INDEX, RESOURCE_MANAGEMENT, DEVELOPMENT_LOG, SESSION_STATE, FIRMWARE_MODIFICATION_LOG) plus `research/`, `history/`, `tests/`, `tools/`, `yefl/`. The remote `.gitignore` is functionally identical to the local one (only a CRLF/LF difference).

Remote documentation is at the `f726aef` level; the local copy is at `58e7e88` and contains the additional decoder-extension and body-comparison work. The local documentation is therefore authoritative and more complete.

The README exists but is a basic landing page; it should be rewritten as a professional project entry point (see cleanup plan).

---

## 7. Tooling and CI

The remote has no GitHub Actions workflows, no issue templates, and no pull request templates. The local repository has no CI configuration either. Adding a minimal test workflow is recommended.

---

## 8. Local vs remote divergence summary

| Aspect | Local (`master`) | Remote (`main`) |
| --- | --- | --- |
| HEAD | `58e7e88` | `39352fa` |
| Shared base | `b0dfd09` ... `f726aef` | `b0dfd09` ... `f726aef` |
| Local-only commits | `8bcda4a`, `58e7e88` | — |
| Remote-only commits | — | `7c2026e` (dump files), `39352fa` (subtree merge) |
| Firmware dumps tracked | no (kept in separate read-only `DUMPS`) | **yes (5 files at root)** |
| Project layout | root-level package | nested under `YEFL/` |
| Decoder coverage | 39,347 rows / 54 mnemonics (98.4%) | 35,022 rows / 35 mnemonics (87.6%) |

---

## 9. Problems discovered

1. **Firmware dumps publicly committed** (high severity) — see section 4.
2. **Unrelated histories merged via subtree** — the remote combines a dump-file commit and the YEFL subtree, making the tree non-standard and complicating synchronization.
3. **Remote is behind local** by two commits of decoder work.
4. **No CI, no issue/PR templates, no repository description or topics.**
5. **README is minimal.**
6. **No license file** — licensing intent is unknown; do not invent one.
7. **Line-ending inconsistency** (CRLF local vs LF remote) — cosmetic, low severity.

---

## 10. Recommended cleanup plan

### Phase 1 — Firmware protection (requires approval for history rewrite)

1. Preserve an independent backup of all five dumps (already present in `DUMPS`; verify hashes).
2. Verify all five SHA-256 values (done — match).
3. Remove the dump files from the current tree (`git rm --cached`).
4. Add exclusion rules to `.gitignore` (`*.MPC`, `VX1100`, `VX1100_2`, `VX1100_burnt`, and a `DUMPS/` convention).
5. Assess history rewrite: the dumps exist only in `7c2026e`. Removing them from history requires rewriting `7c2026e` and `39352fa` (and any descendant). **This is destructive and requires explicit approval.**
6. If approved, use `git filter-repo` or `git filter-branch` to purge the five blobs, then force-push (also requires approval).
7. Document consequences: collaborators must re-clone; commit SHAs change; the `7c2026e`/`39352fa` commits disappear.

### Phase 2 — Structure normalization

Flatten the remote `YEFL/` subtree to the repository root so the remote matches the local layout and the suggested professional structure. This is best done as part of the history rewrite (so the dumps never appear at root) rather than as a separate move commit.

### Phase 3 — Repository hygiene (non-destructive)

- Rewrite README as a professional landing page.
- Add `.github/workflows/tests.yml` running `python -m unittest discover -s tests`.
- Add issue and PR templates.
- Add a repository description and topics via `gh repo edit`.
- Keep dependencies minimal (no new runtime dependencies).

### Phase 4 — Synchronization

- Reconcile local and remote branches (completed: local `master` renamed to `main`, tracking `origin/main`).
- Fast-forward / merge the local-only commits.
- Push the cleaned history (force-push only with approval).

### Phase 5 — Verification

- Run full test suite, SQLite `quick_check`, hash verification, import checks.
- Confirm no dump files tracked.
- Confirm clean worktree.

### Phase 6 — Resume development

Continue the active `maps` hypothesis store task; do not restart Phase 0.

---

## 11. Approval required before proceeding

The following are destructive and require explicit authorization:

- Rewriting public Git history to remove the firmware dump blobs.
- Force-pushing to `main`.
- Deleting the remote `main` branch or any commits.
- Changing repository visibility.

**No destructive action has been taken during this audit.** The local repository and protected corpus are unchanged. `origin` was added and `origin/main` was fetched (read-only).

---

## 12. Immediate next step (non-destructive)

Proceed with the non-destructive cleanup that does not require approval:

- Add `.gitignore` exclusions for firmware dumps.
- Prepare the README rewrite.
- Prepare CI workflow.
- Prepare repository metadata changes.

Then request approval for the history rewrite and force-push before executing them.
