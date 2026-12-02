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


## 6. Utility functions identified (high fan-in)

### `0x0002D4` (28 bytes, fan-in 83) — interrupt context save

Disassembly (independently decoded):

```
0x02D4  MVFC  R0,PSW
0x02D6  LDI   R1,#-0x41
0x02D8  MVFC  R2,PSW
0x02DA  AND   R2,R1
0x02DC  MVTC  R2,PSW          ; mask interrupts
0x02DE  NOP
0x02E0  LD    R2,@fp(0x80BFF8)
0x02E4  ADDI  R2,#-0x4
0x02E6  NOP
0x02E8  ST    R2,@fp(0x80BFF8)
0x02EC  ST    R0,@R2          ; save PSW to software stack
0x02EE  RET
```

This is an interrupt-disable + context-save routine operating on a software stack at
`0x80BFF8`. Called by 83 functions. Confidence: `FIRMWARE_CORRELATED` (direct
instruction evidence).

### `0x0002F0` (24 bytes, fan-in 83) — interrupt context restore

```
0x02F0  LD    R0,@fp(0x80BFF8)
0x02F4  LD    R1,@R0
0x02F6  NOP
0x02F8  LD    R0,@fp(0x80BFF8)
0x02FC  ADDI  R0,#0x4
0x02FE  NOP
0x0300  ST    R0,@fp(0x80BFF8)
0x0304  MVTC  R1,PSW          ; restore PSW
0x0306  RET
```

Paired restore routine. `0x80BFF8` is a candidate software stack/context-save
area (`CANDIDATE`, not verified as RAM).

### `0x0019F0` (18 bytes, fan-in 10) — bit-field helper

Shifts, `NOT`, `OR` — assembles a bit field from two inputs. Candidate utility;
semantics `CANDIDATE`.

### `0x003F000` (18 bytes, fan-in 51) — unknown utility

Too small to disassemble from the sampled region (not targeted). Called by 51
functions. Semantics `UNKNOWN`.

## 7. Evidence update

- `0x80BFF8` is a candidate software stack/context-save area (newly identified).
- `0x0002D4`/`0x0002F0` are interrupt context save/restore (`FIRMWARE_CORRELATED`).
- No sensor/actuator/pin correlation was established.


## 8. Candidate function ranking (by high-addr + CMP + branch score)

Ranked from the Ghidra inventory (functions with body_size >= 100). This is a
triage aid, not a semantic assignment.

| Rank | 6D3 entry | Size | High refs | CMP | Branches | Score | Candidate interpretation |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | `0xD9A0` | 3186 | 17 | 36 | 102 | 155 | Large control routine (counters, thresholds, sub-calls) |
| 2 | `0xE614` | 2394 | 9 | 39 | 71 | 119 | Large control routine |
| 3 | `0x116F8` | 1440 | 0 | 23 | 44 | 67 | Control/branch-heavy routine |
| 4 | `0x4914`/`0x4EC8` | 1460 | 4 | 8 | 54 | 66 | Control/branch-heavy (duplicate bodies) |
| 5 | `0xFF6C` | 1106 | 4 | 20 | 40 | 64 | Control/branch-heavy |
| 6 | `0x036C` | 1252 | 20 | 6 | 34 | 60 | Calibration table lookup |
| 7 | `0x24BC` | 762 | 29 | 0 | 29 | 58 | Configuration/flag initialisation |
| 8 | `0x1F6C` | 976 | 9 | 0 | 37 | 46 | Table-driven routine |
| 9 | `0xC030` | 428 | 0 | 17 | 29 | 46 | Control/branch-heavy |
| 10 | `0xB5F8` | 564 | 4 | 7 | 27 | 38 | Mixed |
| 11 | `0xA594` | 554 | 18 | 0 | 15 | 33 | Table iteration |
| 12 | `0xC2F0` | 514 | 15 | 0 | 0 | 15 | Table/flag access |

6BU equivalents are shifted by a consistent offset (e.g. `0xD9A0` -> `0xDD4C`) and have nearly identical scores.

### Interpretation

- The highest-scoring functions (`0xD9A0`, `0xE614`) are the best candidates for a main control loop, but their semantics are unverified.
- `0x036C` is the best candidate for a calibration-table lookup, but the table's meaning and the input source are unknown.
- `0x24BC` is the best candidate for configuration/flag initialisation.
- None of these functions has been mapped to a documented sensor, actuator, or pin. All correlations remain `UNKNOWN`.

### Next steps

1. Inspect the bodies of `0x036C` and `0xD9A0` for ADC-like or sensor-like idioms (shifts, masks, comparisons against documented thresholds).
2. Compare the 6BU versions for calibration differences.
3. Do not assign semantic names without independent evidence.


## 9. Body inspection of top candidates (0x036C, 0xD9A0, 0x24BC)

The function bodies of the top three candidates were inspected in the stored
Ghidra inventory (6D3, sampled region).

### 0x036C (1252 bytes)

Constants observed: 0, 1, 2, 3, 4, 5, 6, -2, -6, 0xFFFF. Operations: table
indexing (`ADD3 R2,fp(0x809740); ADD R2,R1; LDUH @(R2)`), `MUL` for index
scaling, `CMP`/`BNC` threshold compares, `AND3` masking. Pattern is consistent
with calibration-map evaluation, but no input source, table semantics, or output
consumer could be identified. No documented sensor threshold matches the small
integer constants (which are indices/loop bounds, not physical values).

### 0xD9A0 (3186 bytes)

Constants observed: -1, 1, 4, 0x198 (408), 0xE66 (3686), 0xFFFF. Operations:
counter increment/compare (`0x809184`), `BL` to sub-routines, threshold branches,
stores to `0x809xxx`. Pattern is consistent with a control loop or scheduler with
persistence counters. No DTC number, sensor value, or actuator command is visible.

### 0x24BC (762 bytes)

Constants observed: 0x07, 0x1F, 0x30, 0x70, 0xF0, 0x1E, 0x15, 0x01, 0x05. Operations:
`LDUB`/`STB`/`OR`/`AND`/`OR3` bit manipulation on `0x804xxx` bytes. Pattern is
consistent with configuration/flag initialisation. No sensor or actuator identity
is evident.

### Conclusion

None of the three functions contains an ADC-read idiom, a documented sensor
threshold, or an actuator-drive pattern that can be mapped to a service-manual
specification. Their access patterns are `CANDIDATE` (table lookup, flag init,
control loop) but their sensor/actuator correlations remain `UNKNOWN`. No
semantic names are assigned.
