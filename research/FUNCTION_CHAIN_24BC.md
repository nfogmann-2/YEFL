# Function Chain: init → 0x24BC → 0x36C (Phase 12)

**Date:** 2026-12-02

## Init function

- 6D3: 0xD3A4 (114 instructions). 6BU: 0xD750 (114 instructions).
- Structurally identical with shifted calibration addresses (0x809744->0x809754).
- Calls: 0x308, 0x1074, 0x18B0, 0x1B98, 0xB8D0, 0xB9CC, 0xC2F0, 0x103F0, 0x1064C, 0xD524.
- Reads/writes 0x809744-0x80975C (calibration/counter block).

## 0x24BC (762 bytes)

- Called from 0x1934. Calls 0x2D4, 0x2F0.
- Accesses 0x804xxx byte flags (LDUB/STB via FP offset).
- 2 backward branches (loops) — likely table-driven flag initialization.

## 0x36C (1252 bytes)

- Called from 0x1074. Calls 0x2D4, 0x2F0, 0xFC4, 0x1048, 0x18B0, 0x3F000, 0x3F7F4.
- Accesses 0x809740/0x80973E and 0x80812A.
- 2 backward branches.

## Data flow

| Producer | Data location | Operation | Consumer | Evidence |
|---|---|---|---|---|
| init (0xD3A4) | 0x809744 | LDUH/STH | init itself (counter update) | disassembly |
| init | 0x80974C | increment | init (loop) | LDI R0,#1; ADDI |
| 0x24BC | 0x804xxx | LDUB/STB | 0x24BC (loops) | memory refs |
| 0x36C | 0x809740/0x80973E | LDUH/STH | 0x36C | memory refs |

## Confidence

Chain existence: STRONGLY_SUPPORTED (call graph + memory refs).
Semantic purpose of each function: CANDIDATE (not confirmed).
Native execution of init blocked by 0x800004 (STRICT_STOP).