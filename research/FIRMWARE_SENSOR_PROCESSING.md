# Firmware Sensor Processing — Candidate Analysis

**Date:** 2026-12-02  
**Firmware:** 6D3 `VX1100.MPC` (FW-F1ABD4C9AC6B) and 6BU `Sport.MPC` (FW-5675CD818B25)  
**Confidence:** `UNKNOWN` for all sensor-to-firmware mappings.

## 1. Method

Candidate functions were identified by searching the Ghidra inventories for:
- repeated access to high-address operands (`0x80xxxx`),
- calibration table lookups (`ADD3 … LDUH …`),
- threshold comparisons (`CMP`/`CMPI` followed by branches),
- bit manipulation on byte flags.

Each candidate was then compared against the documented sensor specifications in
`reference/manuals/processed/SENSOR_SPECIFICATIONS.md` and `ECU_PINOUTS.md`.
**No candidate has been mapped to a documented pin or sensor.**

## 2. Normal sensor-processing candidates

| Function | Size | Access pattern | Candidate interpretation | Confidence |
| --- | ---: | --- | --- | --- |
| `0x036C` | 1252 | Table lookup (`ADD3 R2,fp(0x809740); LDUH @(R2)`) with index scaling via `MUL` | Calibration-map evaluation (input index → table value → compare/threshold) | `CANDIDATE` access pattern; `UNKNOWN` sensor |
| `0x24BC` | 762 | Bit masking/setting on `0x804xxx` bytes | Configuration/flag initialisation | `CANDIDATE` access pattern; `UNKNOWN` sensor |
| `0xD9A0` | 3186 | Counters, thresholds, sub-calls, stores to `0x809xxx` | Main control loop / scheduler | `CANDIDATE` access pattern; `UNKNOWN` sensor |
| `0xA594` | 554 | Repeated `ADD3 R4,fp(0x804700)` | Table iteration | `CANDIDATE` |
| `0xB8D0` | 240 | `ADD3` with two indices | Table lookup with two axes | `CANDIDATE` |
| `0xC2F0` | 514 | `ADD3 R4,fp(0x80815a)` plus `LDI R1,#0x80` | Table/flag access | `CANDIDATE` |

## 3. Documented sensors (for correlation attempts)

From `SENSOR_SPECIFICATIONS.md` and `ECU_PINOUTS.md`:
- TPS (pins 41–44), APS (pins 34–37, 49–50), ECT, MAP/IAT, cam, pickup, stator, speed, steering, slant, thermoswitches, oil pressure, fuel sender.

None of these has been mapped to a firmware function or address.

## 4. Conclusion

The firmware contains routines that access a region of memory (`0x804xxx`–`0x809xxx`) via a frame-pointer base, including table lookups and bit manipulation. These are consistent with sensor/actuator processing, but **no specific documented sensor can be mapped to any function or address**. All correlations remain `UNKNOWN`.

## 5. Next steps

1. Compare the 6BU versions of these functions for calibration differences.
2. Look for ADC-read or timer-capture idioms in the disassembly.
3. Do not invent addresses or peripheral assignments.
