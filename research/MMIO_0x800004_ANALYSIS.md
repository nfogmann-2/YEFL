# MMIO Analysis — 0x00800004

**Date:** 2026-12-02
**Confidence:** CANDIDATE (access pattern); UNKNOWN (device role).

## Access

- Instruction: `STB R0,@R1` at 0x0000020C (shared by 6D3 and 6BU).
- R1 = 0x00800004 (loaded by `LD24 R1,#0x800004` at 0x208).
- Value written: 0. Width: 1 byte. Occurs once, during reset/startup.
- Preceding: PSW cleared, R0=0. Following: NOP, then stack pointer init.

## Containing function

0x00000200 (startup vector target). Callers: reset vector at 0x0 (BRA 0x200). Callees: 0xD3A4 (6D3) / 0xD750 (6BU) via BL at 0x22C.

## Cross-references

Memory-reference scan: 0x800004 referenced only in function 0x200 in both variants. No other read or write anywhere in either firmware.

## 6D3 vs 6BU

Byte-identical through 0x22D. No difference.

## Service-manual evidence

None. Service manuals do not publish an ECU memory map. No address-to-peripheral mapping exists.

## Interpretation

Candidate: a byte-sized status/control register initialized to 0 at reset.
Could be: watchdog enable, port direction, interrupt flag, or memory-mapping control.
Cannot be confirmed without hardware tracing or a datasheet.

## Decision

No peripheral model. Default policy STRICT_STOP preserves safe execution stop.
Experimental policies (EXPERIMENTAL_REGISTER) may be used for research but must
be labelled experimental in all reports.