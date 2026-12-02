# Next Task

**Updated:** 2026-12-02 (SESSION-20261202-001)

## Primary objective

Continue Phase 1 evidence work: examine the eight low-identity shared bodies, then investigate the 81,984-byte images. Keep memory-map claims as labelled hypotheses. Native emulation stays blocked.

## Corpus identity (verified)

| File | Embedded identifier | Public match | Consequence |
| --- | --- | --- | --- |
| `VX1100.MPC` / `VX1100_burnt` | `6D38591AB0` @ `0x3FF64` | `6D3-8591A-B0` | Earlier VX1100 ECU |
| `Sport.MPC` | `6BU8591A00` @ `0x3FF64` | `6BU-8591A-00` | Later VX1100 ECU; separate part number |

## Task status

| Task | Status |
| --- | --- |
| Guarded M32R correlation, `Sport.MPC` | COMPLETED / VERIFIED (own inventory, 663 functions) |
| Firmware identifier extraction and cross-check | COMPLETED / VERIFIED |
| Decoder independent cross-check | COMPLETED / VERIFIED (39,347 checked rows, 0 disagreements, 54 mnemonics, 98.4%) |
| 6BU vs 6D3 code-body comparison | COMPLETED; differing 6BU bodies `IDENTIFIED` as M32R |
| GitHub repository audit | COMPLETED (`research/GITHUB_REPOSITORY_AUDIT.md`) |
| Non-destructive GitHub cleanup | COMPLETED (.gitignore, README, CI, metadata) |
| Firmware history remediation | **AWAITING APPROVAL** (destructive: history rewrite + force-push) |
| `maps` hypothesis store | COMPLETED / VERIFIED (versioned, 6 tests, seeded 20 hypotheses) |
| 81,984-byte image interpretation | BLOCKED / UNKNOWN |

## Immediate actions

1. **Examine the eight low-identity shared bodies (next)**
   - Eight shared function entries are below 50% byte identity; the rest are >=50% and most are identical.
   - Check whether they are model-specific routines at the same address or a boundary artefact.

2. **Investigate the 81,984-byte images**
   - The pair differs in 80,927 of 81,984 bytes but shares the final 489 bytes (from `0x13E57`).
   - Test container, compression, encryption, and shared-trailer hypotheses without treating entropy alone as proof.

3. **Plan model-based simulation**
   - Define a simulation interface that consumes named signals and calibration tables, not raw firmware execution.
   - Keep it separate from native emulation and document the boundary.

## Do not do yet

- Do not start a native emulator.
- Do not flash, connect to hardware, or upload firmware data.
- Do not claim an exact MCU part number.
- Do not treat the third-party SLEIGH module's peripheral symbols as 6D3 or 6BU facts.
- Do not modify anything in `C:\Users\NFogmann\Documents\DUMPS`.

## Exit criteria for this task

The decoder cross-check covers the remaining frequent instructions, the memory-map claims are stored as labelled hypotheses, and the 6BU/6D3 comparison is recorded with its confidence boundary. Native emulation remains disabled until an exact device map, peripheral model, and reset behaviour are verified.
