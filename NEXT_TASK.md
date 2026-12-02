# Next Task

**Updated:** 2026-12-02 (SESSION-20261202-001)

## Primary objective

Continue Phase 1 evidence work: inspect candidate firmware functions (0x036C, 0xD9A0, 0x24BC) for sensor/actuator idioms and expand the hardware interface map as evidence allows. Keep memory-map claims as labelled hypotheses. Native emulation stays blocked.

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
| Model-based simulation models | COMPLETED / VERIFIED (3 models, 12 tests) |
| Hardware interface map | COMPLETED / VERIFIED (52 pins, 12 signals, 10 unresolved; no firmware correlations) |
| Model-based simulation models | COMPLETED / VERIFIED (7 models, 12 new tests) |
| Firmware function candidates | COMPLETED / VERIFIED (6 functions inspected; no pin mapping) |
| Model-based simulation interface | COMPLETED / VERIFIED (design + `yefl/simulation.py` + 8 tests) |
| 81,984-byte image interpretation | BLOCKED / UNKNOWN |

## Immediate actions

1. **Identify candidate sensor-consuming functions in firmware (next)**
   - Search the M32R disassembly for functions reading high-address operands or ADC-like values.
   - Map to documented pins only when independently verified by color/function match.
   - Do not invent ECU memory addresses or peripheral mappings.

2. **Implement additional simulation models as evidence allows**
   - ECT, MAP/IAT, fuel-pump models done (documented limits only).
   - Add more only when documented specs exist.

## Do not do yet

- Do not start a native emulator.
- Do not flash, connect to hardware, or upload firmware data.
- Do not claim an exact MCU part number.
- Do not treat the third-party SLEIGH module's peripheral symbols as 6D3 or 6BU facts.
- Do not modify anything in `C:\Users\NFogmann\Documents\DUMPS`.

## Exit criteria for this task

The decoder cross-check covers the remaining frequent instructions, the memory-map claims are stored as labelled hypotheses, and the 6BU/6D3 comparison is recorded with its confidence boundary. Native emulation remains disabled until an exact device map, peripheral model, and reset behaviour are verified.
