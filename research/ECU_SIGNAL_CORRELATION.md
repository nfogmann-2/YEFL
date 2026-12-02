# ECU Signal Correlation — Documented vs Firmware

**Date:** 2026-12-02  
**Status:** No firmware correlations established. This document records the *attempt* and its limits.

## 1. Method

For each documented signal, the correlation process is:

1. Identify the documented physical signal and its expected electrical behaviour (from `reference/manuals/processed/`).
2. Search the firmware research for candidate references (offsets, functions, instructions).
3. Record why the evidence supports (or does not support) the correlation.
4. Record alternative explanations.
5. Assign a confidence classification.

## 2. Candidate signals and status

| Signal | Documented behaviour | Firmware evidence | Correlation confidence |
| --- | --- | --- | --- |
| TPS (throttle position) | Closed 0.45–0.95 V (2005) / 0.6–0.9 V (2010); open >80° / >70° | None identified | `UNKNOWN` |
| APS (accelerator position) | 2010 ch.7 continuity tables (ECM terminals 34–37, 49–50); 2005 not published | None identified | `UNKNOWN` |
| Pickup coil | Peak voltage 8.0/6.9/19.4/25.1 V (2005) / 6.0/5.0/17.0/23.0 V (2010) | None identified | `UNKNOWN` |
| Fuel injector control | Peak 110–160 V; resistance 11.5–12.5 Ω | None identified | `UNKNOWN` |
| Ignition coil control | Peak 130–200 V; primary 0.18–0.28 Ω | None identified | `UNKNOWN` |
| Fuel pump | Resistance 0.2–0.6 Ω; 15 A fuse | None identified | `UNKNOWN` |
| ECU power/ground | 12 V at terminal 53 | None identified | `UNKNOWN` |
| High-address operands | `0x800004`, `0x807F54`, `0x807FF4`, `0x807FF8`, `0x808000` (firmware-side) | Observed in reset/init code; role unverified | `CANDIDATE` (not mapped to any pin) |

## 3. Why no correlations are claimed

- A pinout does not prove a firmware address.
- A matching numerical value does not prove a signal-processing routine.
- A plausible function name does not prove hardware connectivity.
- The firmware's high-address operands (`0x800004` etc.) are `CANDIDATE` peripherals with no verified device assignment, and no manual page maps them to a specific pin.
- No service manual publishes an ECU memory map or peripheral register assignment.

## 4. Next steps (future work)

1. Build a source-backed hardware interface map (done: `research/HARDWARE_INTERFACE_MAP.json`).
2. Identify candidate firmware functions that consume sensor-like values (e.g. ADC reads) using the M32R disassembly.
3. Map those functions to documented pins only when a colour/function match is independently verified.
4. Record every correlation with its evidence and alternative explanations.

## 5. Preserved unresolved items

All items from `PRIMARY_MODEL_HANDOFF.md` §7 are preserved and remain `UNKNOWN`. No new inferences were added.
