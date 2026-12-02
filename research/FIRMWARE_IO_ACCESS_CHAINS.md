# Firmware I/O Access Chains

**Date:** 2026-12-02  
**Confidence:** `CANDIDATE`/`UNKNOWN`. No complete chain is confirmed.

## 1. Chain I1 — Interrupt context save/restore (verified utility)

- **Functions:** `0x02D4` → caller → `0x02F0`.
- **Evidence:** direct BL edges (fan-in 83 each); disassembly shows PSW mask + stack push/pop at `0x80BFF8`.
- **Confidence:** `FIRMWARE_CORRELATED` for the utility; `UNKNOWN` for callers' dependence.

## 2. Chain I2 — Calibration table lookup (candidate)

- **Function:** `0x036C` (1252 bytes).
- **Accesses:** `0x809740`, `0x80973e`, `0x80812a`, `0x8080e0`.
- **Pattern:** `ADD3` indexing + `LDUH` + `CMP`/`BNC` threshold.
- **Confidence:** `CANDIDATE` access pattern; `UNKNOWN` semantics.

## 3. Chain I3 — Configuration/flag init (candidate)

- **Function:** `0x24BC` (762 bytes).
- **Accesses:** `0x804401`, `0x804409`, `0x80423d`, `0x804237`, `0x804238`, `0x804239`, `0x804060`, `0x804067`.
- **Pattern:** `LDUB`/`STB`/`OR`/`AND` bit manipulation.
- **Confidence:** `CANDIDATE`.

## 4. Chain I4 — Main control loop (candidate)

- **Function:** `0xD9A0` (3186 bytes).
- **Accesses:** `0x8090e4`, `0x809184`, `0x8095d8`, `0x8091d6`, `0x8091ce`, `0x809180`, `0x8095c4`, `0x8095c8`.
- **Pattern:** counters, thresholds, sub-calls, stores.
- **Confidence:** `CANDIDATE`.

## 5. Missing links

No complete input→output chain is confirmed. Register-level data flow is not tracked. All candidate chains have `UNKNOWN` stages.
