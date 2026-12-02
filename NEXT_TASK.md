# Next Task

**Updated:** 2026-12-02 (SESSION-20261202-001)

## Primary objective

Phase 1 evidence work is substantially complete. Remaining work: inspect candidate firmware function bodies (0x036C, 0xD9A0, 0x24BC) for sensor/actuator idioms; expand the hardware interface map only as new evidence emerges. Keep memory-map claims as labelled hypotheses. Native emulation stays blocked.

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
| `maps` hypothesis store | COMPLETED / VERIFIED (versioned, 6 tests, seeded 20 hypotheses) |
| Model-based simulation models | COMPLETED / VERIFIED (3 models, 12 tests) |
| Hardware interface map | COMPLETED / VERIFIED (58 pins, 12 signals, 10 unresolved; no firmware correlations) |
| Model-based simulation interface | COMPLETED / VERIFIED (design + `yefl/simulation.py` + 8 tests) |
| Model-based simulation models | COMPLETED / VERIFIED (22 models, 64 tests) |
| Firmware function candidates | COMPLETED / VERIFIED (6 functions inspected; no pin mapping) |
| Firmware peripheral access | COMPLETED / VERIFIED (reset/init sequence documented; candidate regions) |
| Call graph / data flow / signal chains | COMPLETED / VERIFIED (626/620 edges, 0 unresolved) |
| 81,984-byte image interpretation | BLOCKED / UNKNOWN (high-entropy; no standard magic/compression/periodicity) |
| GitHub repository audit & cleanup | COMPLETED (firmware dumps purged from history; CI added) |

## Immediate actions

1. **Inspect candidate function bodies for sensor/actuator idioms (next)**
   - Examine 0x036C (calibration lookup), 0xD9A0 (control loop), 0x24BC (config init) for ADC-like or sensor-like patterns.
   - Map to documented pins only when independently verified. Do not fabricate addresses.

2. **Expand hardware interface map as evidence emerges**
   - Add entries only when new documented evidence supports them.
   - Preserve all unresolved ambiguities.

3. **Implement additional simulation models as evidence allows**
   - Only when documented specs exist. Do not invent transfer functions.

## Do not do yet

- Do not start a native emulator.
- Do not flash, connect to hardware, or upload firmware data.
- Do not claim an exact MCU part number.
- Do not treat the third-party SLEIGH module's peripheral symbols as 6D3 or 6BU facts.
- Do not modify anything in `C:\Users\NFogmann\Documents\DUMPS`.

## Exit criteria for this task

The decoder cross-check covers the remaining frequent instructions, the memory-map claims are stored as labelled hypotheses, and the 6BU/6D3 comparison is recorded with its confidence boundary. Native emulation remains disabled until an exact device map, peripheral model, and reset behaviour are verified.
