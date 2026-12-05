# Session State

**Last updated:** 2026-12-05
**Project root:** `C:\Users\NFogmann\Documents\YEFL`
**Protected corpus:** `C:\Users\NFogmann\Documents\DUMPS` (read-only, unchanged)
**Git HEAD:** `80d4425` on `main` (plus this session's working-tree changes)
**Test suite:** 219 tests, OK (2026-12-05)

## Current milestone

Phase 26: YDS 1.33 database container recovery. The YDS Windows application is
the current active research target, not the M32R firmware. The shipped
`*.dbf` database format is now structurally recovered and implemented in
`tools/yds_db.py`, with tests in `tests/test_yds_db.py`.

## Current task

Decode per-file record semantics of the YDS database corpus (Comm and System
databases) on top of the verified container. The container and common header
are `VERIFIED`; field meanings, signal mappings, and scaling are `UNKNOWN`.

## Task status

| Item | Status |
| --- | --- |
| Protected corpus hashes | `VERIFIED` unchanged |
| M32R instruction set for both 512 KiB images | `IDENTIFIED` (exact MCU `UNKNOWN`) |
| Native M32R execution | Blocked by unverified memory map/peripherals/reset |
| 81,984-byte files | **Excluded** (firmware backups; do not analyze) |
| YDS installation inventory (Phase 14) | `VERIFIED` |
| YDS PE / driver / device chain (Phases 15–22) | `IDENTIFIED` / `CANDIDATE` per phase handoff |
| YDS database corpus discovered (40 `.dbf`) | `VERIFIED` |
| Common 80-byte DB header | `VERIFIED` (40/40 files) |
| Fixed-record container model | `VERIFIED` (37/40 files) |
| Text encoding (`ASCII \| 0x80`) | `CANDIDATE` |
| Per-file field/record semantics | `UNKNOWN` |
| DB parser + tests | `VERIFIED` (`tools/yds_db.py`, `tests/test_yds_db.py`) |

## Last verified build/test result

`python -m unittest discover -s tests` → **219 tests, OK** (2026-12-05).
`ResourceWarning: unclosed database` messages appear during tests but the suite
passes; tracked as a known cosmetic issue.

## Repository state

- Actual HEAD is `80d4425` ("Phase 24: YDS DB init function analysis").
- Older documents referencing `6cd3707`/`7412509`, "Phase 4", or "50 tests" are
  stale; this file supersedes them.
- Raw YDS traces, Ghidra decompilation, `FUNCTION_DATABASE.sqlite`, and
  reconstructed DB bytes live under
  `research/yds/full_reverse_engineering/` and are deliberately **Git-ignored**
  (proprietary/local-only).
- The canonical committed DB format report is
  `research/yds/YDS_DB_CONTAINER_FORMAT.md`.

## YDS database findings (this phase)

- Corpus: 40 `*.dbf` files — 12 `Comm` + 28 `Sys` (`SE0000`–`SE0018`,
  `SE1000`–`SE1010`), in `C:\Program Files\YDS\InstImage\DB` and a
  byte-identical duplicate under `C:\Users\Public\Documents\YDIS\DB`.
- Common 80-byte header: filename[12], tag1[10], tag2[10], code[7],
  flags[5], date[9], version[8], zero[4], description[15].
- Container at `0x50`: `record_count`, `record_size`, `field_count`,
  `descriptor_size=6`; then `field_count × 6` descriptors
  `(u16 id, u16 offset, u16 length)`; then `record_count × record_size`
  records; optional 2-byte `0xFFFF` terminator.
- Exact size equation holds for 37/40 files. Non-conforming:
  `SEByte.dbf`, `SEMap.dbf`, `SEPat.dbf`.
- `Sys` records: 64 bytes, 37 shared descriptors, not text.
- Text records (`SEItem`, `SEUnit`, `SEForm`, `SEMess`, `SESwitch`):
  `u16 id` + fixed-width text encoded as ASCII with bit 7 mostly set
  (`0xA0` = space, `0xAA` = `*`, id `0` = placeholder row, id `0xFFFF` =
  terminator). `SEConv` bodies are formula strings over `X`; `SESwitch` uses a
  high-byte id namespace (`0x1001..0x1006`) for labelled states.
- The earlier "82-byte + 8-byte + N×12" DB claim is `REJECTED` as a
  file-container model; see the canonical report §7.

## Firmware analysis state (unchanged, secondary)

| Firmware | Size | Identifier | Architecture |
| --- | ---: | --- | --- |
| `VX1100.MPC` / `VX1100_burnt` | 524,288 | `6D38591AB0` @ `0x3FF64` | M32R big-endian `IDENTIFIED` |
| `Sport.MPC` | 524,288 | `6BU8591A00` @ `0x3FF64` | M32R big-endian `IDENTIFIED` |
| `VX1100` / `VX1100_2` | 81,984 | — | **Excluded from analysis** |

## Active blockers

- Exact MCU part number, complete memory map, peripheral semantics, and
  hardware-traced reset behaviour remain unproven.
- YDS DB field/record semantics, UI scaling, ECU protocol, and IOCTL codes for
  `\\.\YDISDevice0` remain `UNKNOWN` (hardware-dependent).
- `SEByte.dbf`, `SEMap.dbf`, `SEPat.dbf` do not follow the fixed-record model.

## Next action

1. Decode per-file record layouts and cross-reference `SEItem`/`SEUnit`/
   `SEForm`/`SEConv`/`SEAct`/`SEMess` identifiers.
2. Determine whether the `Sys` 37-field schema is model-year-independent.
3. Cross-check the on-disk container against YDS loader routines
   (`0x411CD0`, `0x4A7B90`) to confirm the in-memory layout.
4. Continue down the ranked unresolved-question list; keep hardware claims
   `UNKNOWN`.

## Recovery instructions

1. Read `AGENTS.md`, `PROJECT_STATUS.md`, this file, `NEXT_TASK.md`.
2. Confirm protected hashes against `RESOURCE_MANAGEMENT.md`.
3. Run `python -m unittest discover -s tests`.
4. Check `git status` — raw YDS artifacts must stay ignored.
5. Resume at "Next action"; do not restart earlier phases.
