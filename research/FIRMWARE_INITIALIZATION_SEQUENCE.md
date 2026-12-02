# Firmware Initialization Sequence

**Date:** 2026-12-02  
**Confidence:** Reset sequence `VERIFIED` (byte-level, independently decoded); init function `CANDIDATE`.

## 1. Reset entry

`0x00000000`: `BRA 0x00000200` (shared by 6D3 and 6BU, byte-identical through 0x22D).

## 2. Startup sequence (0x200–0x230, shared)

```
0x200  LDI   R0,#0x0
0x202  MVTC  R0,PSW          ; clear PSW
0x204  LDI   R0,#0x0
0x206  NOP
0x208  LD24  R1,#0x800004
0x20C  STB   R0,@R1          ; write 0 to 0x800004
0x20E  NOP
0x210  LD24  R2,#0x807F54
0x214  MVTC  R2,SPI          ; SPI = 0x807F54
0x216  NOP
0x218  LD24  R3,#0x807FF4
0x21C  LD24  R0,#0x807FF8
0x220  ST    R3,@R0          ; *0x807FF8 = 0x807FF4
0x222  NOP
0x224  LD24  FP,#0x808000    ; FP = 0x808000
0x228  LDI   R0,#0x0
0x22A  MVTC  R0,PSW
0x22C  BL    0x0000D3A4     ; call init
0x230  BRA   0x00000200      ; loop
```

## 3. Init function (0xD3A4)

Called from the reset sequence. Its body is not in the sampled region (beyond 0x11xxx). Role: `CANDIDATE` (initialization). Not verified.

## 4. Candidate peripheral initialisation

`0x24BC` (762 bytes) performs flag initialisation on `0x804xxx` bytes. Candidate init routine (`CANDIDATE`). Called from unknown callers (fan-in not in sample).

## 5. Unknown execution paths

- Whether `0xD3A4` configures peripherals, RAM, or calibration tables is `UNKNOWN`.
- Whether interrupts are enabled after init is `UNKNOWN`.
- The periodic execution path (timer interrupt → control loop) is `UNKNOWN`.
- `0x80BFF8` software stack usage during interrupts is `CANDIDATE`.
