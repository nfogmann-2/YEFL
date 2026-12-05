# Session State

**Last updated:** 2026-12-05
**Project root:** `C:\Users\NFogmann\Documents\YEFL`
**Protected corpus:** `C:\Users\NFogmann\Documents\DUMPS` (read-only, unchanged)
**Git HEAD:** `89b9fa1` on `main` (Phase 27 working-tree changes on top)
**Test suite:** 226 tests, OK (2026-12-05)

## Current milestone

Phase 27: YDS 1.33 `Sys` record semantics. The container (Phase 26) is
`VERIFIED`; the 64-byte `Sys` records now have field-level cross-references to
the `Comm` tables, validated by referential-integrity tests over all 2,334
shipped records. Implemented in `tools/yds_db.py` and `tests/test_yds_db.py`;
reported in `research/yds/YDS_DB_RECORD_SEMANTICS.md`.

## Current task

Close the remaining semantic gaps: `f5` selector, `f36`/`f37` raw range,
`f2`/`f3`/`f6`/`f35` flags, `SEAct` link meaning, and the three non-conforming
files (`SEByte.dbf`, `SEMap.dbf`, `SEPat.dbf`). The loader cross-check against
YDS routines `0x411CD0`/`0x4A7B90` is still open.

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
| `Sys` field cross-references (`f4`/`f8`/`f9`/`f24..31`) | `IDENTIFIED` (2,106/2,106 etc.) |
| `f7` polymorphic target (`SEConv`/`SEAct`/`SEBit`) | `IDENTIFIED` (2,320/2,334; 12 are `SEConv` id 32 gap) |
| `f5` selector / `f36`/`f37` raw range / flags | `CANDIDATE`/`UNKNOWN` |
| DB parser + tests | `VERIFIED` (`tools/yds_db.py`, `tests/test_yds_db.py`) |

## Last verified build/test result

`python -m unittest discover -s tests` → **226 tests, OK** (2026-12-05).
`ResourceWarning: unclosed database` messages appear during tests but the suite
passes; tracked as a known cosmetic issue.

## Repository state

- Actual HEAD is `89b9fa1` ("Phase 26: recover YDS DB container format and
  reconcile project state"); Phase 27 adds the record-semantics work.
- Older documents referencing `80d4425`, `6cd3707`/`7412509`, "Phase 4", or
  "50 tests" are stale; this file supersedes them.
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

## YDS record semantics (Phase 27)

- All 28 `Sys` files: 2,334 records, 64 bytes, identical 37-field schema.
- `f4` → `SEItem` (2,106/2,106), `f8` → `SEForm` (1,346/1,346),
  `f9` → `SEUnit` (1,504/1,504), `f24..f31` → `SEBit` eight diagnostic slots
  (898/922; the 24 misses are only `33` and `12311`).
- `f7` is polymorphic and resolved by row kind: numeric rows (`f8` present) →
  `SEConv`, status/header rows (`f7 >= 0x1000`) → `SEBit`, action rows →
  `SEAct`. Rates: 99.11% / 100% / 100%; the 12 numeric misses are all the
  skipped `SEConv` id `32`.
- `SEConv` semantics confirmed by paired items/units: engine speed `0 = X`,
  battery `8 = X/10`, TPS `10 = X*5/1024`, water temp `24 = X-40`,
  vehicle speed `68/69 = X/100*3.6` / `X/100*2.237`. Conversions are
  **per-model**: Engine speed is `X` in `SE0002` but `X*50` in `SE0000`.
- `SEBit` grammar: `2818` item, `2819` `SESwitch`, `2821..2823` `SEMess`
  steps; 63/63, 45/45, 20/20, 24/24 distinct values resolve.
- `f5` is **not** a clean ECU frame offset (rejected); it is a small
  source/selector byte, varies per model and may be `0xFF`.
- `max`/`min`/`step` (float32) and `f36`/`f37` (raw display range) are
  display-level, `CANDIDATE` where the rule is not uniform.

## Firmware analysis state (unchanged, secondary)

| Firmware | Size | Identifier | Architecture |
| --- | ---: | --- | --- |
| `VX1100.MPC` / `VX1100_burnt` | 524,288 | `6D38591AB0` @ `0x3FF64` | M32R big-endian `IDENTIFIED` |
| `Sport.MPC` | 524,288 | `6BU8591A00` @ `0x3FF64` | M32R big-endian `IDENTIFIED` |
| `VX1100` / `VX1100_2` | 81,984 | — | **Excluded from analysis** |

## Active blockers

- Exact MCU part number, complete memory map, peripheral semantics, and
  hardware-traced reset behaviour remain unproven.
- YDS DB residual semantics (`f5`, `f36`/`f37`, flag bits, `SEAct` links), UI
  scaling, ECU protocol, and IOCTL codes for `\\.\YDISDevice0` remain
  `UNKNOWN`/`CANDIDATE` (hardware-dependent).
- `SEByte.dbf`, `SEMap.dbf`, `SEPat.dbf` do not follow the fixed-record model.

## Next action

1. Resolve `f5`, `f36`/`f37`, `f2`/`f3`/`f6`/`f35`, and `SEAct` link semantics
   with co-occurrence tests; keep the loader cross-check separate.
2. Characterise `SEByte.dbf`, `SEMap.dbf`, `SEPat.dbf` grammars individually.
3. Cross-check the on-disk container and field map against YDS loader routines
   (`0x411CD0`, `0x4A7B90`) to confirm the in-memory layout.
4. Keep hardware claims `UNKNOWN`; do not touch the excluded 81,984-byte files.

## Recovery instructions

1. Read `AGENTS.md`, `PROJECT_STATUS.md`, this file, `NEXT_TASK.md`.
2. Confirm protected hashes against `RESOURCE_MANAGEMENT.md`.
3. Run `python -m unittest discover -s tests`.
4. Check `git status` — raw YDS artifacts must stay ignored.
5. Resume at "Next action"; do not restart earlier phases.
