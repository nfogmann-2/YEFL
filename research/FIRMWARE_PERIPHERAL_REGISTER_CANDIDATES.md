# Firmware Peripheral Register Candidates

**Date:** 2026-12-02  
**Confidence:** `CANDIDATE` for access patterns; `UNKNOWN` for device assignment.

## 1. Reset/init operands (shared, byte-identical through 0x22D)

| Address | Inferred role | Evidence | Confidence |
| --- | --- | --- | --- |
| `0x800004` | byte register/status (written 0 at reset) | `STB R0,@R1` at `0x20C` | `CANDIDATE` |
| `0x807F54` | initial stack pointer (SPI) | `MVTC R2,SPI` at `0x214` | `CANDIDATE` |
| `0x807FF4` | pointer target | stored to `0x807FF8` at `0x220` | `CANDIDATE` |
| `0x807FF8` | pointer slot | `ST R3,@R0` at `0x220` | `CANDIDATE` |
| `0x808000` | frame pointer base / RAM base | `LD24 FP,#0x808000` at `0x224` | `CANDIDATE` |
| `0x80BFF8` | software context-save stack | `0x02D4`/`0x02F0` push/pop | `CANDIDATE` |

## 2. Top candidate regions

See `research/FIRMWARE_MEMORY_MAP.md`. Regions `0x804000`, `0x808000`, `0x809000` are the most heavily accessed. Their roles (RAM, calibration, peripheral) are `UNKNOWN`.

## 3. Candidate peripheral classes

No address has been assigned to ADC, timer, injector driver, ignition output, sensor input, or communication interface. The service manuals do not publish an ECU memory map. All such assignments remain `UNKNOWN`.

## 4. What would be needed to upgrade confidence

- A datasheet or schematic mapping these addresses to specific peripherals.
- Hardware tracing (oscilloscope/logic analyzer) correlating pin activity with memory accesses.
- Firmware code that configures a known peripheral register with a documented value.

None of the above is available. Do not fabricate assignments.
