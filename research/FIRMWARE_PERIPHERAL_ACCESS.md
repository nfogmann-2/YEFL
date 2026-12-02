# Firmware Peripheral Access — Candidate Map

**Date:** 2026-12-02  
**Firmware:** 6D3 `VX1100.MPC` (FW-F1ABD4C9AC6B) and 6BU `Sport.MPC` (FW-5675CD818B25)  
**Confidence:** `CANDIDATE` — no verified device assignment.

## 1. Reset/init sequence (shared, byte-identical through 0x22D)

See `research/ECU_SIGNAL_CORRELATION.md` §2. The reset sequence establishes candidate memory bases:

| Address | Inferred role | Confidence |
| --- | --- | --- |
| `0x800004` | byte register/status (written 0 at reset) | `CANDIDATE` |
| `0x807F54` | initial stack pointer (SPI) | `CANDIDATE` |
| `0x807FF4` | pointer target | `CANDIDATE` |
| `0x807FF8` | pointer slot | `CANDIDATE` |
| `0x808000` | frame pointer base / RAM base | `CANDIDATE` |

## 2. High-address access pattern

Both firmware images contain **~344–346 references to `0x80xxxx` addresses** across **~104–105 functions**. The vast majority use `ADD3 Rd,fp(0x80xxxx)` (i.e. `Rd = FP + offset`, where FP is the frame-pointer base established at reset). This indicates a region of RAM/peripheral space accessed via base-plus-offset, consistent with the `0x808000` frame-pointer base.

Top functions by number of high-address references (6D3):

| Function entry | Size (bytes) | Refs | Notes |
| --- | ---: | ---: | --- |
| `0x24BC` | 762 | 29 | Many `ADD3 R4,fp(0x8040xx)` — likely a table-driven routine |
| `0x036C` | 1252 | 20 | `ADD3 R2/R3/R4,fp(0x8097xx)` |
| `0xA594` | 554 | 18 | `ADD3 R4,fp(0x804700)` (repeated) |
| `0xD9A0` | 3186 | 17 | Largest function; many `ADD3 R0,fp(0x8091xx/0x8095xx)` |
| `0xB8D0` | 240 | 16 | `ADD3 R0/R1,fp(0x809dxx/0x809exx)` |
| `0xC2F0` | 514 | 15 | `ADD3 R4,fp(0x80815a)` plus `LDI R1,#0x80` |
| `0x1F6C` | 976 | 9 | `ADD3 R4,fp(0x80420x)` |
| `0xE614` | 2394 | 9 | `LDI R1,#0x80`, `LD24 R0,#0x8000` |

The 6BU image has the same structure with shifted addresses (e.g. `0x809740` → `0x809750`), consistent with a different calibration's data layout.

## 3. What is NOT established

- No function has been mapped to a specific sensor, actuator, or documented pin.
- The `0x80xxxx` addresses are `CANDIDATE` RAM/peripheral bases, not verified device assignments.
- The service manuals do not publish an ECU memory map, so no address can be confirmed as a specific sensor/actuator register.
- Function names are Ghidra-generated (`FUN_...`) and carry no semantic claim.

## 4. Candidate sensor/actuator correlations

None established. The reset/init sequence and the high-address access pattern are firmware-side observations only. Mapping them to documented pins (TPS, APS, pickup, injectors, ignition, fuel pump, etc.) requires independent evidence that does not currently exist.

## 5. Confidence

| Claim | Confidence |
| --- | --- |
| Reset/init sequence uses `0x800004`, `0x807F54`, `0x807FF4`, `0x807FF8`, `0x808000` | `VERIFIED` (instruction-level, independently decoded) |
| `0x807F54` is the initial stack pointer | `CANDIDATE` (inferred from `MVTC R2,SPI`) |
| `0x808000` is a RAM/frame-pointer base | `CANDIDATE` (inferred from `LD24 FP,#0x808000`) |
| `0x800004` is a peripheral register | `CANDIDATE` |
| Any function maps to a documented sensor/actuator | `UNKNOWN` |
| Any pin maps to a firmware address | `UNKNOWN` |

## 6. Next steps

1. Inspect the bodies of the top high-address-access functions (e.g. `0x24BC`, `0x036C`, `0xD9A0`) to see whether they read ADC-like values or drive outputs. Even then, mapping to a specific pin requires hardware evidence.
2. Compare the 6BU versions of these functions for calibration differences.
3. Do not invent addresses or peripheral assignments.
