# Next Task

**Updated:** 2026-12-05
**Active track:** YDS 1.33 Windows application reverse engineering (Phase 27)
**HEAD at update:** `89b9fa1`

## Primary objective

Close the remaining YDS database semantics on top of the `IDENTIFIED` field
map: `f5` selector, `f36`/`f37` raw range, flag bytes, `SEAct` links, and the
three non-conforming files. Then cross-check against the loader and return to
the ranked unresolved questions in
`research/yds/full_reverse_engineering/UNRESOLVED_QUESTIONS.md` (local-only)
and the committed phase handoffs.

## Immediate actions

1. **Residual `Sys` field semantics** (`CANDIDATE` → `IDENTIFIED` where evidence allows)
   - `f5`: small source/selector byte (not a linear frame offset); test whether
     it selects data source/page and why it is often `0xFF`.
   - `f36`/`f37`: test the "raw display range" reading over all rows with the
     row's own `SEConv` formula; document non-monotonic temperature cases.
   - `f2`, `f3`, `f6`, `f35`: classify by co-occurrence with row kind and UI
     structure; do not guess ECU meaning.
   - `SEAct` `2306..2316` `SEBit` links: test "related tests after action".

2. **Outlier grammars**
   - `SEByte.dbf`, `SEMap.dbf`, `SEPat.dbf` do not satisfy the fixed-record
     container. Characterise each one separately; `SEMap.dbf` contains
     little-endian float32 tables (descending 99, 95, 91, … with a 20-byte
     stride at `0x90`) — a `CANDIDATE` calibration/breakpoint map.

3. **Loader cross-check**
   - Confirm that the on-disk container and the `f4`/`f7`/`f8`/`f9` mapping
     match the in-memory structures parsed by YDS loader routines
     (`0x411CD0`, `0x4A7B90`). Re-derive any earlier loader statement from the
     decompilation; raw artifacts stay local.

4. **Corpus hygiene**
   - Raw traces, decompiled code, SQLite indexes, and reconstructed DB bytes
     stay under the Git-ignored `research/yds/full_reverse_engineering/`.
   - Only synthesis documents and deterministic tooling are committed.

## Do not do yet

- Do not analyze, decompress, decrypt, or reconstruct 81,984-byte files; they
  are firmware backups and explicitly out of scope.
- Do not connect to an ECU, flash, or write to `\\.\YDISDevice0` or any serial
  port.
- Do not upload firmware bytes, proprietary database bytes, strings, or hashes
  to external services.
- Do not claim an exact MCU part number or invent peripheral semantics.
- Do not weaken the native M32R strict-MMIO stop policy.
- Do not modify anything in `C:\Users\NFogmann\Documents\DUMPS`.

## Exit criteria for this task

The container parser and its tests remain green; each decoded record family has
a written evidence trail and confidence label; the loader cross-check either
confirms the on-disk model or documents the discrepancy. Hardware-dependent
claims remain `UNKNOWN`.
