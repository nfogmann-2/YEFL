# Next Task

**Updated:** 2026-12-05
**Active track:** YDS 1.33 Windows application reverse engineering (Phase 26)
**HEAD at update:** `80d4425`

## Primary objective

Decode the YDS database corpus on top of the verified container: per-file
record layouts, identifier cross-references, and the mapping to UI parameters.
Then return to the ranked unresolved questions in
`research/yds/full_reverse_engineering/UNRESOLVED_QUESTIONS.md` (local-only)
and the committed phase handoffs.

## Immediate actions

1. **Per-file record decoding** (`CANDIDATE` → `IDENTIFIED` where evidence allows)
   - `Comm\SEItem.dbf` (371 records), `SEUnit.dbf` (24), `SEForm.dbf` (18),
     `SEConv.dbf` (63), `SEAct.dbf` (97), `SEMess.dbf` (283),
     `SESwitch.dbf` (10), `SEBit.dbf` (1083), `SEAnybit.dbf` (1).
   - Determine whether record ids cross-reference the same id space as `Sys`
     records and whether `SEForm`/`SEUnit` index into `SEItem`.
   - Keep every inference labelled; do not guess ECU semantics.

2. **System schema stability**
   - All 28 `Sys` files share `record_size=64`, `field_count=37`, and the same
     descriptors. Test whether this is a fixed schema or a per-model-year
     constant by looking for other shipped model databases.
   - The 37 descriptors and their `0xFF` sentinels / float32 fields are
     structurally `VERIFIED`; their meaning is `UNKNOWN`.

3. **Outlier grammars**
   - `SEByte.dbf`, `SEMap.dbf`, `SEPat.dbf` do not satisfy the fixed-record
     container. Characterise each one separately; `SEMap.dbf` contains
     little-endian float32 tables (descending 99, 95, 91, … with a 20-byte
     stride at `0x90`) — a `CANDIDATE` calibration/breakpoint map.

4. **Loader cross-check**
   - Confirm that the on-disk container matches the in-memory structures parsed
     by YDS loader routines (`0x411CD0`, `0x4A7B90`). The earlier
     "82+8+N×12" claim is `REJECTED` as a file-container description; any
     statement about those routines must be re-derived.

5. **Corpus hygiene**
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
