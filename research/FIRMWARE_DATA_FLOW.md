# Firmware Data Flow — 6D3 and 6BU

**Date:** 2026-12-02  
**Source:** `workspace/reports/m32r_callgraph.json` (memory refs, top addresses)  
**Confidence:** `CANDIDATE` for access patterns; `UNKNOWN` for semantics.

## 1. Memory access pattern

Both firmware images access a region `0x804xxx`–`0x809xxx` via `ADD3 Rd,fp(0x80xxxx)` (base + offset, where FP is the frame-pointer base established at reset, `0x808000` candidate). Additionally `0x80BFF8` is a software context-save stack (interrupt save/restore at `0x02D4`/`0x02F0`).

Top memory addresses by reference count (6D3):

| Address | Refs | Notes |
| --- | ---: | --- |
| `0x809740` | (table) | Indexed by `0x036C` (calibration lookup candidate) |
| `0x804060` | (table) | Indexed by `0x24BC` (config/flag candidate) |
| `0x804700` | (table) | Indexed by `0xA594` (table iteration) |
| `0x80BFF8` | (stack) | Software context-save area (interrupt save/restore) |

Exact per-address counts are in `m32r_callgraph.json → top_memory_addresses`.

## 2. Data-flow edges established

- Direct `BL` call edges: 626 (6D3), 620 (6BU). All targets resolve.
- Memory read/write edges: `ADD3`/`LD`/`ST`/`LDUH`/`STH`/`LDUB`/`STB` to `0x80xxxx` addresses, recorded per function in `memory_refs`.
- Register propagation is **not** fully tracked (no SSA/register analysis); edges beyond direct calls and memory addresses are `UNKNOWN`.

## 3. What is NOT established

- No end-to-end data flow from a sensor pin to a control output.
- No register-level propagation (M32R register allocation not modeled).
- No stack-slot tracking beyond the context-save area.
- No alias analysis.

## 4. Limitations

- Only the first 20,000 sampled instructions; functions beyond `~0x11xxx` have incomplete memory-ref lists.
- Ghidra instruction boundaries are heuristic.
- Function semantics are unknown; all functions are `FUN_...`.
