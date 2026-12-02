# Firmware Subsystem Analysis — 6D3 and 6BU

**Date:** 2026-12-02  
**Confidence:** `CANDIDATE` / `UNKNOWN`. No subsystem is confirmed.

## 1. Sensor acquisition

No confirmed sensor-acquisition routine. Candidate: `0x036C` (table lookup with
index scaling). The documented sensors (TPS, APS, ECT, MAP/IAT, pickup, etc.) have
no firmware mapping.

## 2. Sensor conversion

No confirmed conversion routine. Candidate table lookups (`0x036C`, `0xA594`,
`0xB8D0`) may implement calibration curves, but their inputs/outputs are unknown.

## 3. Control logic

Candidate: `0xD9A0` (3186 bytes) — large routine with counters, thresholds, and
sub-calls. Possibly a main control loop or scheduler. Role `CANDIDATE`.

## 4. Actuator output

No confirmed actuator-drive routine. Bit manipulation on `0x804xxx` bytes
(`0x24BC`) may set output flags, but no pin or actuator is mapped.

## 5. Diagnostics

No confirmed diagnostic routine. `0xD9A0` contains counter/threshold idioms
consistent with persistence timers, but no DTC number or fault state is visible.
See `research/FIRMWARE_DIAGNOSTIC_CANDIDATES.md`.

## 6. Initialization

The reset/init sequence at `0x200` (shared) initializes PSW, SPI, FP, and a
pointer slot, then calls `0xD3A4` and loops. `0x24BC` performs flag
initialisation on `0x804xxx` bytes. Candidate: `0x24BC` is an init routine
(`CANDIDATE`).
