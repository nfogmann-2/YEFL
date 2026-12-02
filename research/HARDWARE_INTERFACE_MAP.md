# Hardware Interface Map — Yamaha VX (6D3 / 6BU)

Source-backed, version-separated map of documented ECU (ECM) pins, signals, and connectors. Full structured data: `research/HARDWARE_INTERFACE_MAP.json`.

Confidence labels: `DOCUMENTED`, `VISUALLY_IDENTIFIED`, `FIRMWARE_CORRELATED`, `INFERRED`, `UNKNOWN`.

## 1. Connector correspondence (confirmed by color matching)

| 2005 connector | Terminals | 2010 numbering | Evidence |
| --- | --- | --- | --- |
| ECM L (first strip) | 1–26 | 1–26 | 10/10 color matches |
| ECM L (second strip) | 1–26 | 27–52 | 8 color matches |
| ECM M | 1–34 | 53–86 | 10/10 sample matches |

Physical connectors are unchanged; only the printed numbering scheme changed (continuous 1–86 in 2010 vs per-connector restart in 2005). `INFERRED` (high confidence).

## 2. Documented signals

See `research/HARDWARE_INTERFACE_MAP.json → signals` for the full list (TPS, APS, pickup, injectors, ignition, fuel pump, ECT, MAP/IAT, cam, stator, speed, steering, slant, thermoswitches, oil pressure, fuel sender, battery, ECU power/ground, starter, relays). Each entry carries electrical characteristics, source, and confidence. All characteristics are taken from `SENSOR_SPECIFICATIONS.md` / `ACTUATOR_SPECIFICATIONS.md` / `ECU_PINOUTS.md`.

## 3. Documented pins

See `research/HARDWARE_INTERFACE_MAP.json → pins` for the full per-terminal table (40+ documented terminals with 2005/2010 colors, function, confidence, source). Key pins:

| Pin | 2005 color | 2010 color | Function |
| --- | --- | --- | --- |
| 41 | B/O | B/O | TPS ground |
| 42 | P | P | TPS signal |
| 43 | P/W | P/B | TPS (color change) |
| 44 | O | O | TPS supply |
| 49 | O | O/R | APS2 supply (color change) |
| 50 | O | O/W | APS8 supply (color change) |
| 53 | — | — | ECM battery power input (12 V) |
| 58 | Pu/R | Pu/R | Injector #1 control |
| 59 | Pu/B | Pu/B | Injector #2 control |
| 60 | B/G | B/G | Ignition cylinder #4 |
| 61 | B/Y | B/Y | Ignition cylinder #3 |
| 83 | Pu/G | Pu/G | Injector #4 control |
| 84 | Pu/Y | Pu/Y | Injector #3 control |
| 85 | B/R | B/R | Ignition cylinder #1 |
| 86 | B/W | B/W | Ignition cylinder #2 |

## 4. Firmware correlation

**Status: NOT ATTEMPTED.** No firmware offset, register, or peripheral assignment has been correlated with these documented pins. Correlation requires independent evidence from the firmware images and is future work.

Candidate firmware images: `FW-F1ABD4C9AC6B` (VX1100.MPC, 6D3), `FW-5675CD818B25` (Sport.MPC, 6BU).

Firmware-side observations that remain `CANDIDATE` (not mapped to any pin): high-address operands `0x800004`, `0x807F54`, `0x807FF4`, `0x807FF8`, `0x808000`; `0x3FFFA` is an ASCII identifier field.

## 5. Unresolved (preserved, not resolved)

See `research/HARDWARE_INTERFACE_MAP.json → unresolved` and `PRIMARY_MODEL_HANDOFF.md` §7. Key items:

1. APS ECM pairing conflict (2010) — color-based pairing used, flagged.
2. ECM L1 pins 5/6 (L/B, W) vs 2010 (B/O, B/O) — root cause unknown.
3. Terminal 3 (2005 G/O vs 2010 unlabeled) — `UNKNOWN`.
4. Pickup resistance measurement-point ambiguity (W–B vs W/B–B/O).
5. Symbol-font terminal glyphs partially decoded.
6. 2005 Trouble Analysis Chart dots not extracted.
7. Joint couplers 1–3 routing not traced.
8. 2005 steering-sensor lead colors not published.

## 6. Simulation signal mapping (proposed, not implemented)

Candidate inputs for future model-based simulation models (see `research/MODEL_BASED_SIMULATION_DESIGN.md`):

- `tps_voltage` (V) — from `SENSOR_SPECIFICATIONS.md` (closed 0.45–0.95 V / 0.6–0.9 V).
- `fuel_pressure_kpa` — 320–327 (2005) / 319–340 (2010).
- `pickup_peak_voltage` (V) — documented limits per year.

No firmware addresses are assigned. No behavior is implemented yet.
