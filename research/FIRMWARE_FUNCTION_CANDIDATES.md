# Firmware Function Candidates — High-Address Access

**Date:** 2026-12-02  
**Firmware:** 6D3 `VX1100.MPC` (FW-F1ABD4C9AC6B)  
**Confidence:** `CANDIDATE` for access patterns; `UNKNOWN` for sensor/actuator identity.

## 1. Method

The top functions by number of `0x80xxxx` references (from `research/FIRMWARE_PERIPHERAL_ACCESS.md`) were inspected in the stored Ghidra inventory. Each function's disassembly was read; its apparent role was inferred from instruction patterns (loads/stores, arithmetic, branches, calls). **No function has been mapped to a documented pin, sensor, or actuator.**

## 2. Candidate functions

### `0x24BC` (762 bytes, 29 refs) — configuration / flag initialisation

Accesses `0x804401`, `0x804409`, `0x80423d`, `0x804237`, `0x804238`, `0x804239`, `0x804060`, `0x804067`. Pattern: `LDUB`/`LDUH` from `0x804xxx`, bit masking (`AND`, `OR`, `OR3`), then `STB`/`STH` back. Reads a status byte, tests bits, conditionally writes flag bytes. Looks like a configuration/flag initialisation routine, not a sensor reader.

- Candidate role: **configuration init** (`CANDIDATE`).
- No documented sensor/actuator can be assigned.

### `0x036C` (1252 bytes, 20 refs) — table-driven lookup

Accesses `0x809740`, `0x80973e`, `0x80812a`, `0x8080e0`. Pattern: indexes into a table (`ADD3 R2,fp(0x809740); ADD R2,R1; LDUH R3,@(R2)`), compares results, branches. Uses `MUL` for index scaling. Looks like a calibration-map lookup (input index → table value → compare/threshold).

- Candidate role: **calibration table lookup** (`CANDIDATE`).
- Could consume a sensor-derived index, but which sensor is `UNKNOWN`.
- Consistent with the model-based simulation concept of a lookup table, but no table has been identified.

### `0xD9A0` (3186 bytes, 17 refs) — large control routine

Accesses `0x8090e4`, `0x809184`, `0x8095d8`, `0x8091d6`, `0x8091ce`, `0x809180`, `0x8095c4`, `0x8095c8`. Calls sub-routines (`0xF35C`, `0xF3BC`, `0xF4B4`, `0xF530`, `0xF580`, `0x3F000`, `0x19F0`). Contains counters (`0x809184` incremented, compared to 4), threshold tests, and stores to `0x809xxx`. Looks like a main control loop or scheduler.

- Candidate role: **main control / scheduler** (`CANDIDATE`).
- No documented sensor/actuator can be assigned.

### `0xA594` (554 bytes, 18 refs)

Repeated `ADD3 R4,fp(0x804700)` accesses. Likely a per-element loop over a small table. Role `CANDIDATE` (table iteration); identity unknown.

### `0xB8D0` (240 bytes, 16 refs)

`ADD3 R0/R1,fp(0x809dxx/0x809exx)` — table lookups with two indices. Role `CANDIDATE`.

### `0xC2F0` (514 bytes, 15 refs)

`ADD3 R4,fp(0x80815a)` plus `LDI R1,#0x80`. Role `CANDIDATE`.

## 3. What is NOT established

- No function reads a value that can be tied to a documented sensor pin (TPS, APS, pickup, etc.).
- No function drives a value that can be tied to a documented actuator (injector, ignition, fuel pump).
- The `0x80xxxx` addresses are `CANDIDATE` RAM/peripheral bases, not verified device assignments.
- Function names are Ghidra-generated and carry no semantic claim.

## 4. Conclusion

The firmware contains routines that access a region of memory (`0x804xxx`–`0x809xxx`) via a frame-pointer base, including table lookups and bit manipulation. These are consistent with sensor/actuator processing, but **no specific documented pin or sensor can be mapped to any function or address**. The confidence for all pin-to-firmware correlations remains `UNKNOWN`.

## 5. Next steps

1. Compare the 6BU versions of these functions for calibration differences.
2. Look for ADC-read or timer-capture idioms in the disassembly.
3. Do not invent addresses or peripheral assignments.
