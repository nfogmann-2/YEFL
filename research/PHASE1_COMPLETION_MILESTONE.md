# YEFL Phase 1 Completion Milestone

**Date:** 2026-12-02  
**Commit:** (see final state)  
**Status:** Phase 1 evidence work is substantially complete.

## 1. What was established

### Firmware identification
- `VX1100.MPC` (6D3-8591A-B0) and `Sport.MPC` (6BU-8591A-00) are both M32R big-endian executables (`IDENTIFIED`).
- Independent decoder cross-check: 39,347 of 40,000 sampled instructions, 54 mnemonics, 0 disagreements (`VERIFIED` for checked subset).
- 6BU differing code bodies are `IDENTIFIED` as M32R (body comparison: 100% BL landing, cosine 0.9998).
- 187 shared function entries; 140 byte-identical bodies; mean identity 0.9475.

### Memory and peripheral analysis
- Reset/init sequence documented (0x200–0x22E, shared, byte-identical).
- High-address operands (0x800004, 0x807F54, 0x807FF4, 0x807FF8, 0x808000) are `CANDIDATE` (inferred roles, not verified).
- ~104 functions access 0x80xxxx addresses; top candidates documented.
- 6D3 and 6BU memory access structure is highly conserved.
- No pin-to-firmware-address correlations established (`UNKNOWN`).

### Service manual integration
- 1,052 pages processed (704 + 348), 100% page-marker verification.
- ECU pinouts (58 pins), sensor/actuator specs, DTCs (common + 2005-only 48, 2010-only 252/253), wiring diagrams, model differences.
- `technical_facts.json`: 67 facts, 18 DTCs, source SHA-256.
- All documented ambiguities preserved as `UNKNOWN`.

### Simulation framework
- 22 documented-spec models (TPS, APS, ECT, MAP, IAT, pickup, fuel pressure, fuel pump, cam, stator peak, speed, ignition coil, injector, thermoswitch, oil pressure, fuel sender, steering, slant, stator resistance, buzzer, remote receiver, starter cranking).
- Fault injection framework (deterministic electrical-consequence layer).
- `maps` hypothesis store (versioned, 6D3 and 6BU, seeded).
- 158 tests, all passing.

### Repository hygiene
- GitHub repository cleaned: firmware dumps purged from history, structure flattened, CI added, README professionalized.
- No original firmware dumps or PDFs committed.

## 2. What remains unknown

- Exact MCU part number.
- Full memory map and peripheral assignment.
- Reset/startup semantics (not hardware-traced).
- 81,984-byte image pair interpretation.
- All pin-to-firmware correlations.
- 8 low-identity shared function bodies (boundary artefacts + calibration differences, explained).

## 3. Next meaningful work requires

Phase 1 evidence work is substantially complete. Further progress requires one of:

1. **New documented evidence** (additional service manual pages, datasheets, schematics).
2. **Hardware tracing** (oscilloscope/logic analyzer on a real ECU).
3. **Deeper firmware analysis** of candidate functions (0x036C, 0xD9A0, 0x24BC) for ADC/sensor idioms — high effort, low certainty.
4. **Phase 2 decision** to proceed with model-based simulation of documented sensor chains (without firmware execution).

Native emulation remains blocked until the exact MCU, memory map, and reset behaviour are verified.

## 4. Recommended next task

**Phase 2: deeper firmware analysis of candidate functions** — inspect 0x036C, 0xD9A0, 0x24BC for ADC-read or sensor-like idioms, and attempt correlation with documented pins only when independently verified. Do not fabricate addresses.

Alternatively, **expand the hardware interface map** only when new documented evidence supports an entry.
