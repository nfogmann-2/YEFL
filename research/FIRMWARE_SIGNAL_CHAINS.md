# Firmware Signal Chains — Candidate Chains

**Date:** 2026-12-02  
**Confidence:** All chains are `CANDIDATE` or `UNKNOWN`. No complete chain is confirmed.

## 1. Method

A processing chain is a sequence of functions connected by `BL` edges and/or
shared memory addresses. Each edge must have an evidence basis. Missing stages
are marked `UNKNOWN`, not filled with guesses.

## 2. Candidate chains identified

### Chain S1 — Interrupt context save/restore (verified utility)

- **Functions:** `0x02D4` (save) → caller → `0x02F0` (restore).
- **Evidence:** direct `BL` edges (fan-in 83 each); disassembly shows PSW mask +
  stack push/pop at `0x80BFF8`.
- **Confidence:** `FIRMWARE_CORRELATED` for the utility itself; `UNKNOWN` for
  which callers depend on it for sensor processing.
- **Stages:** input acquisition (caller-dependent), context save, context restore.

### Chain S2 — Calibration table lookup (candidate)

- **Function:** `0x036C` (1252 bytes).
- **Evidence:** `ADD3`/`LDUH` table indexing with `MUL` scaling; threshold
  compares (`CMP`/`BNC`); accesses `0x809740`, `0x80973e`, `0x80812a`.
- **Candidate stages:** raw value → index scaling → table lookup → compare → branch.
- **Unknown:** input source, table contents/semantics, output consumer.
- **Confidence:** `CANDIDATE` access pattern; `UNKNOWN` semantics.

### Chain S3 — Configuration/flag initialisation (candidate)

- **Function:** `0x24BC` (762 bytes).
- **Evidence:** bit masking/setting on `0x804xxx` bytes (`LDUB`/`STB`/`OR`/`AND`).
- **Candidate stages:** read config byte → mask/set bits → write back.
- **Unknown:** which flags, which subsystem.
- **Confidence:** `CANDIDATE`.

### Chain S4 — Main control loop (candidate)

- **Function:** `0xD9A0` (3186 bytes).
- **Evidence:** calls `0xF35C`, `0xF3BC`, `0xF4B4`, `0xF530`, `0xF580`,
  `0x3F000`, `0x19F0`; counters (`0x809184`), thresholds, stores to `0x809xxx`.
- **Candidate stages:** periodic execution → multiple sub-calls → state update.
- **Unknown:** trigger, period, which sensors/actuators.
- **Confidence:** `CANDIDATE`.

## 3. What is NOT established

- No complete input→output chain is confirmed.
- No sensor-to-firmware-address mapping exists.
- No actuator drive path is identified.
- No diagnostic chain is confirmed.

## 4. Limitations

- Only sampled instructions (first 20,000 rows).
- Function boundaries are heuristic.
- Register-level data flow is not tracked.
- All function semantics are unverified.
