# Firmware Hardware Correlation — Candidates and Unknowns

**Date:** 2026-12-02  
**Confidence:** No confirmed correlations. All entries are `CANDIDATE` or `UNKNOWN`.

## 1. Firmware-side candidates (unmapped to pins)

| Firmware observation | Candidate interpretation | Documented pin | Correlation |
| --- | --- | --- | --- |
| `0x800004` (written 0 at reset) | byte register/status | none | `UNKNOWN` |
| `0x807F54` (SPI init) | stack pointer base | none | `UNKNOWN` |
| `0x807FF4`/`0x807FF8` | pointer slot | none | `UNKNOWN` |
| `0x808000` (FP init) | RAM/frame-pointer base | none | `UNKNOWN` |
| `0x80BFF8` | software context-save stack | none | `UNKNOWN` |
| `0x804xxx` region | candidate RAM/flags | none | `UNKNOWN` |
| `0x808xxx` region | candidate RAM/state | none | `UNKNOWN` |
| `0x809xxx` region | candidate calibration tables | none | `UNKNOWN` |

## 2. Documented pins (from service manuals)

See `research/HARDWARE_INTERFACE_MAP.md` and `reference/manuals/processed/ECU_PINOUTS.md`. 58 documented pins, 12 signals. None mapped to a firmware address.

## 3. Why no correlations are established

- A pinout does not prove a firmware address.
- A matching numerical value does not prove a signal-processing routine.
- The service manuals do not publish an ECU memory map.
- No hardware tracing has been performed.

## 4. What would be needed

- A datasheet or schematic mapping pins to MCU registers.
- Hardware tracing (oscilloscope/logic analyzer).
- Firmware code configuring a known peripheral register with a documented value.

None is available. Do not fabricate assignments.
