# Firmware Peripheral Variant Comparison — 6D3 vs 6BU

**Date:** 2026-12-02  
**Source:** `workspace/reports/m32r_callgraph.json`, `workspace/reports/m32r_body_compare.json`, `workspace/reports/m32r_memory_access.json`

## 1. Memory regions

| Region | 6D3 distinct addrs | 6BU distinct addrs | Notes |
| --- | ---: | ---: | --- |
| `0x804000` | 199 | 199 | identical count |
| `0x808000` | 247 | 238 | 6BU slightly fewer |
| `0x809000` | 255 | 262 | 6BU slightly more |

Top addresses are the same in both (e.g. `0x8042FC`, `0x8042FE`, `0x804224`), with shifted table addresses (e.g. `0x809740` → `0x809750`).

## 2. Access patterns

- Read/write counts nearly identical (8079/8037).
- Function counts with memory refs: 304 (6D3) vs 308 (6BU).
- High-address refs: 344 (6D3) vs 346 (6BU).

## 3. Initialization

Both share the reset/init sequence at `0x200` (byte-identical through `0x22D`), including the same high-address operands. `CANDIDATE` roles are the same in both.

## 4. Call graph

- Shared entries: 187. Unique: 470 (6D3), 476 (6BU).
- Top callees shared (11 of 15).
- BL edges: 626 vs 620.

## 5. Functional implications

- Memory access structure is highly conserved.
- Address shifts in table regions suggest different calibration data layouts, not different hardware.
- No evidence of different peripheral access architecture.
- 6BU differing bodies are `IDENTIFIED` as M32R (body comparison).

## 6. Unknowns

- Whether address shifts reflect calibration values or RAM layout differences.
- Whether any function's semantics differ.
- Whether 6BU has additional functions not present in 6D3 (476 unique entries).
