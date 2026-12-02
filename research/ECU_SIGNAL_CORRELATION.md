# ECU Signal Correlation — Documented vs Firmware

**Date:** 2026-12-02 (updated)  
**Status:** No direct pin-to-firmware-address correlations established. Firmware-side reset/init sequence documented below.

## 1. Method

For each documented signal, the correlation process is:

1. Identify the documented physical signal and its expected electrical behaviour (from `reference/manuals/processed/`).
2. Search the firmware research for candidate references (offsets, functions, instructions).
3. Record why the evidence supports (or does not support) the correlation.
4. Record alternative explanations.
5. Assign a confidence classification.

A pinout does not prove a firmware address. A matching numerical value does not prove a signal-processing routine. A plausible function name does not prove hardware connectivity.

## 2. Firmware-side reset/init sequence (6D3 and 6BU, byte-identical through 0x22D)

Both 512 KiB images share the same reset/init sequence at `0x200` (reached via `0x0 -> BRA 0x200`). The disassembly is identical in both images:

```
0x200  LDI   R0,#0x0
0x202  MVTC  R0,PSW          ; clear PSW
0x204  LDI   R0,#0x0
0x206  NOP
0x208  LD24  R1,#0x800004
0x20C  STB   R0,@R1          ; write 0 to 0x800004
0x20E  NOP
0x210  LD24  R2,#0x807F54
0x214  MVTC  R2,SPI          ; SPI (stack pointer init) = 0x807F54
0x216  NOP
0x218  LD24  R3,#0x807FF4
0x21C  LD24  R0,#0x807FF8
0x220  ST    R3,@R0          ; *0x807FF8 = 0x807FF4
0x222  NOP
0x224  LD24  FP,#0x808000    ; frame pointer base = 0x808000
0x228  LDI   R0,#0x0
0x22A  MVTC  R0,PSW
0x22C  BL    0x0000D3A4     ; call init
0x230  BRA   0x00000200      ; loop
```

Instruction-level evidence (independent decoder cross-check covers `LD24`, `ST`, `STB`, `MVTC`, `BL`, `BRA`).

Interpretation of the high-address operands (all `CANDIDATE`, not verified against a datasheet):

| Address | Inferred role | Evidence | Confidence |
| --- | --- | --- | --- |
| `0x800004` | byte register / status (written 0 at reset) | `STB R0,@R1` with R1=0x800004 | `CANDIDATE` |
| `0x807F54` | initial stack pointer (SPI) | `MVTC R2,SPI` with R2=0x807F54 | `CANDIDATE` |
| `0x807FF4` | pointer target | stored to `0x807FF8` | `CANDIDATE` |
| `0x807FF8` | pointer slot | `ST R3,@R0` with R0=0x807FF8 | `CANDIDATE` |
| `0x808000` | frame pointer base / RAM base | `LD24 FP,#0x808000` | `CANDIDATE` |

These are firmware-side *observations*. The service manuals do not publish an ECU memory map, so none of these addresses is confirmed as RAM, a peripheral register, or a specific sensor/actuator. They are recorded in the `maps` hypothesis store as `CANDIDATE` peripherals/RAM.

## 3. Candidate signal correlations

| Signal (documented) | Documented behaviour | Firmware evidence | Correlation confidence |
| --- | --- | --- | --- |
| TPS (throttle position) | Closed 0.45–0.95 V (2005) / 0.6–0.9 V (2010) | None identified | `UNKNOWN` |
| APS (accelerator position) | 2010 ch.7 continuity tables (ECM terminals 34–37, 49–50) | None identified | `UNKNOWN` |
| Pickup coil | Peak voltage limits per year | None identified | `UNKNOWN` |
| Fuel injector control | Peak 110–160 V; resistance 11.5–12.5 Ω | None identified | `UNKNOWN` |
| Ignition coil control | Peak 130–200 V; primary 0.18–0.28 Ω | None identified | `UNKNOWN` |
| Fuel pump | Resistance 0.2–0.6 Ω; 15 A fuse | None identified | `UNKNOWN` |
| ECU power/ground | 12 V at terminal 53 | None identified | `UNKNOWN` |
| High-address operands | (firmware-side) | Reset/init sequence above | `CANDIDATE` (not mapped to any pin) |

## 4. Why no pin-to-firmware correlations are claimed

- A pinout does not prove a firmware address.
- A matching numerical value does not prove a signal-processing routine.
- A plausible function name does not prove hardware connectivity.
- The firmware's high-address operands are `CANDIDATE` peripherals with no verified device assignment, and no manual page maps them to a specific pin.
- No service manual publishes an ECU memory map or peripheral register assignment.

## 5. Next steps (future work)

1. Identify candidate firmware functions that consume sensor-like values (e.g. ADC reads) using the M32R disassembly.
2. Map those functions to documented pins only when a colour/function match is independently verified.
3. Record every correlation with its evidence and alternative explanations.

## 6. Preserved unresolved items

All items from `PRIMARY_MODEL_HANDOFF.md` §7 are preserved and remain `UNKNOWN`. No new inferences were added.
