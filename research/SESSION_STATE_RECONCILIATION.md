# Session State Reconciliation

**Date:** 2026-12-05
**Purpose:** reconcile the persistent project documents with the actual
repository and evidence state, so later agents do not act on stale claims.

## 1. Verified baseline

| Item | Actual value | How verified |
| --- | --- | --- |
| Git HEAD at reconciliation start | `80d4425` — "Phase 24: YDS DB init function analysis" | `git log --oneline -3` |
| Branch | `main`, tracking `origin/main` | `git status` |
| Test suite | **219 tests, OK** | `python -m unittest discover -s tests` |
| `VX1100.MPC` | 524,288 bytes, SHA-256 `f1abd4c9…6d0929` | direct SHA-256 |
| `Sport.MPC` | 524,288 bytes, SHA-256 `5675cd81…3a70dc` | direct SHA-256 |
| `VX1100` | 81,984 bytes, SHA-256 `f1ce8fa1…85e131` | direct SHA-256 (then excluded) |
| `VX1100_2` | 81,984 bytes, SHA-256 `64b75bcf…5d6c50` | direct SHA-256 (then excluded) |
| `VX1100_burnt` | 524,288 bytes, same SHA-256 as `VX1100.MPC` | direct SHA-256 |

The five firmware files are unchanged. They are the only protected-corpus
objects used as evidence.

## 2. Important corpus observation (do not "clean")

`C:\Users\NFogmann\Documents\DUMPS` also contains pre-existing non-corpus
entries: a `YEFL\` directory, a `.git\` directory, and a 10-byte `query` file.
These are **not** firmware evidence and were **not** created or modified in this
session (directory mtimes predate it). Because the protected corpus must not be
modified, renamed, or deleted, they are left untouched. Future agents must:

- verify only the five known firmware files when checking corpus integrity;
- not use `DUMPS\YEFL` as a source of project truth;
- not run Git commands against `DUMPS` or publish anything from it.

This is recorded as a governance risk, not an invitation to clean the directory.

## 3. Document classification

| Document / claim | Classification | Corrected statement |
| --- | --- | --- |
| `SESSION_STATE.md`: "Phase 4", HEAD `6cd3707`, 50/172 tests | **OBSOLETE** | Actual state is Phase 26, HEAD `80d4425`, 219 tests. File rewritten. |
| `PROJECT_STATUS.md`: "Phase 0/1", M32R-only | **INCOMPLETE** | YDS Phases 14–26 completed; new YDS section added. |
| `NEXT_TASK.md`: 81,984-byte investigation still pending | **OBSOLETE** | Files are excluded by user decision. Queue rewritten to YDS DB semantics. |
| `KNOWN_ISSUES.md`: 81,984-byte images "remain opaque/UNKNOWN" | **OBSOLETE** | Replaced by an explicit exclusion rule. |
| `YDS_INSTALLATION_INVENTORY.md`: "~40 Sys .dbf files" | **INCOMPLETE** | Exactly 28 Sys `.dbf` files: `SE0000`–`SE0018`, `SE1000`–`SE1007`, `SE1010`. |
| `YDS_INSTALLATION_INVENTORY.md`: "No readable parameter strings found" | **MISDOCUMENTED** | The DB text is ASCII with bit 7 set; standard ASCII extraction misses it. Decoding with `byte & 0x7F` yields names such as `Engine speed`. |
| `full_reverse_engineering/DATABASE_FORMAT.md`: "82-byte primary + 8-byte secondary + N×12 entries" | **REJECTED** (as file container) | Actual model is an 80-byte common header plus a fixed-record container with 6-byte descriptors. Corrected locally and superseded by `research/yds/YDS_DB_CONTAINER_FORMAT.md`. |
| `DATABASE_PARSER.md`: parser sketch for the rejected model | **REJECTED** | Replaced by `tools/yds_db.py`. |
| `PHASE_22_HANDOFF.md` / `PHASE_23_HANDOFF.md`: "DB format remains undecoded" | **OBSOLETE** | Container recovered; field semantics remain `UNKNOWN`. |
| Checkpoint claim "205 tests" | **STALE** | 219 tests after the DB parser tests were added. |

## 4. Corrected YDS database facts

- **Corpus:** 40 `.dbf` files = 12 `Comm` + 28 `Sys`. The `Comm` directory has
  13 entries total because it also contains `SESpec.dll`; `SESpec.dll` is not a
  database.
- **Duplicate tree:** `C:\Program Files\YDS\InstImage\DB` and
  `C:\Users\Public\Documents\YDIS\DB` contain the same 40 relative paths with
  identical SHA-256 values.
- **Common header:** 80 bytes (`0x00`–`0x4F`): filename[12], tag1[10],
  tag2[10], code[7], flags[5], date[9], version[8], zero[4], description[15].
  Verified in 40/40 files; the filename field matches the on-disk name.
- **Container:** at `0x50`, `u16 record_count`, `u16 record_size`,
  `u16 field_count`, `u16 descriptor_size` (always 6); at `0x58`,
  `field_count × 6` descriptors `(u16 id, u16 offset, u16 length)`; then
  `record_count × record_size` records; optional 2-byte `0xFFFF` terminator.
- **Conformance:** 37/40 files satisfy the exact size equation and descriptor
  invariants. Non-conforming: `SEByte.dbf`, `SEMap.dbf`, `SEPat.dbf`.
- **System records:** 64 bytes, 37 shared field descriptors, not text.
- **Text records:** `u16 id` + fixed-width text; bytes are ASCII with bit 7
  mostly set (`0xA0` = space, `0xAA` = `*`). `id = 0` is a placeholder row,
  `id = 0xFFFF` is a terminator record. Some characters (e.g. digit `1`) are
  stored without bit 7, so masking bit 7 is the robust rule.
- **Id ranges:** `SEUnit` `0..22`, `SEForm` `0..16`, `SEConv` `0..69` with
  `26..32` absent, `SEItem` `0..369` plus terminator.
- **`SEConv` bodies** are formula strings over `X` (`X*25`, `X-30`, `X/10`,
  `X/100*2.237`, …), `VERIFIED` as contents and `CANDIDATE` as expressions.
- **`SESwitch`** uses a high-byte id namespace (`0x1001..0x1006`) for labelled
  states; meaning `UNKNOWN`.
- **Confidence:** container/header `VERIFIED`; text encoding `CANDIDATE`;
  field meanings, signal mapping, scaling, and UI semantics `UNKNOWN`.

## 5. Exclusion rule (authoritative)

Any file of exactly **81,984 bytes** is a firmware backup and is excluded from
analysis. Do not investigate entropy, compression, encryption, container
format, or reconstruction. This rule is in `AGENTS.md`, `KNOWN_ISSUES.md`, and
`NEXT_TASK.md`, and overrides older research queue entries. The two 81,984-byte
files were hashed once for integrity and are otherwise untouched.

## 6. Repository hygiene decisions

- Raw YDS decompilation, Frida traces, `FUNCTION_DATABASE.sqlite`, and
  reconstructed DB bytes remain under the Git-ignored
  `research/yds/full_reverse_engineering/`.
- `tools/ghidra_projects/` is Git-ignored (large, machine-specific).
- Only deterministic tools (`tools/yds_db.py`) and synthesis documents are
  committed.

## 7. Reproduction

```powershell
python -m unittest discover -s tests
python -m unittest tests.test_yds_db
python tools/yds_db.py "C:\Program Files\YDS\InstImage\DB"
```

## 8. Remaining unknowns

1. Meaning of header flags at `0x27–0x2B` and of the container fields beyond
   their structural role.
2. Mapping of `SEItem`/`SEUnit`/`SEForm`/`SEConv`/`SEAct`/`SEMess` identifiers
   to ECU signals, units, formats, and UI rows.
3. Record grammar of `SEByte`, `SEMap`, `SEPat`.
4. Whether the 37-field `Sys` schema is fixed across all model years.
5. Confirmation that the in-memory loader structures match the on-disk
   container (`0x411CD0`, `0x4A7B90`).
