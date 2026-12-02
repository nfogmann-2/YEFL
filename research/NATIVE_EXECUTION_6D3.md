# Native Execution — 6D3 (VX1100.MPC)

**Date:** 2026-12-02
**Confidence:** Reset/startup execution `EXPERIMENTAL` (verified as reproducible); 0x800004 access `CANDIDATE`.

## Reset/startup (shared with 6BU through 0x22D)

1. 0x00000000: BRA 0x00000200
2. 0x00000200: LDI R0,#0; MVTC R0,PSW (clear PSW, SM=0 -> R15=SPI)
3. 0x00000204: LDI R0,#0
4. 0x00000206: NOP
5. 0x00000208: LD24 R1,#0x800004
6. 0x0000020C: STB R0,@R1  -> writes 0 to 0x800004  (FIRST UNKNOWN HARDWARE ACCESS)
7. 0x0000020E: NOP
8. 0x00000210: LD24 R2,#0x807F54; MVTC R2,SPI
9. 0x00000218: LD24 R3,#0x807FF4; LD24 R0,#0x807FF8; ST R3,@R0
10. 0x00000224: LD24 FP,#0x808000; LDI R0,#0; MVTC R0,PSW
11. 0x0000022C: BL 0x0000D3A4 (init, CANDIDATE)

## First unknown access: 0x00800004, write, value 0, width 1, originating instruction STB at 0x20C.

0x800004 is referenced only here in both firmware variants (memory-ref scan: single function 0x200). No other code reads or writes it. Service manuals do not publish an ECU memory map. Role remains CANDIDATE (byte register/status written 0 at reset). No peripheral model implemented; execution stops safely.