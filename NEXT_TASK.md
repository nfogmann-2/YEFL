# Next Task

**Updated:** 2026-12-02 (SESSION-20261202-001)

## Primary objective

Continue Phase 1 evidence work: plan model-based simulation (separate from native emulation). Keep memory-map claims as labelled hypotheses. Native emulation stays blocked.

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

1. **Plan model-based simulation (next)**
   - Define a simulation interface that consumes named signals and calibration tables, not raw firmware execution.
   - Keep it separate from native emulation and document the boundary.

2. **Correlate documented ECU pinouts with firmware research**
   - Build a source-backed hardware interface map from `reference/manuals/processed/ECU_PINOUTS.md`.
   - Identify which documented sensors/actuators can be mapped to firmware behavior.
   - Do not invent ECU memory addresses or peripheral mappings.

## Do not do yet

- Do not start a native emulator.
- Do not flash, connect to hardware, or upload firmware data.
- Do not claim an exact MCU part number.
- Do not treat the third-party SLEIGH module's peripheral symbols as 6D3 or 6BU facts.
- Do not modify anything in `C:\Users\NFogmann\Documents\DUMPS`.

## Exit criteria for this task

The decoder cross-check covers the remaining frequent instructions, the memory-map claims are stored as labelled hypotheses, and the 6BU/6D3 comparison is recorded with its confidence boundary. Native emulation remains disabled until an exact device map, peripheral model, and reset behaviour are verified.
