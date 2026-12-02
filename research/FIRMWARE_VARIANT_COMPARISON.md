# Firmware Variant Comparison — 6D3 vs 6BU Call Graph and Data Flow

**Date:** 2026-12-02  
**Source:** `workspace/reports/m32r_callgraph.json`, `workspace/reports/m32r_body_compare.json`

## 1. Function inventory

| Measure | 6D3 | 6BU |
| --- | ---: | ---: |
| Functions | 657 | 663 |
| BL edges | 626 | 620 |
| Shared entries | 187 | 187 |
| Unique entries | 470 | 476 |
| Unresolved targets | 0 | 0 |

## 2. Call graph

- Top callees are shared (11 of top 15): `0x02D4`, `0x02F0`, `0x2B9C`, `0x2BE4`, `0x19F0`, `0x3F000`, etc.
- Fan-out distribution is nearly identical.
- All BL targets resolve to function entries in both variants.

## 3. Shared vs modified bodies

- 140 of 187 shared entries are byte-identical.
- 47 differ (mean identity 0.9475).
- 8 are below 50% identity (boundary artefacts + calibration differences).
- See `research/M32R_BODY_COMPARISON.md`.

## 4. Data references

- 6D3: 3877 memory refs across 657 functions; 6BU: 3813 across 663.
- Top memory-access functions are the same in both (with address shifts, e.g. `0x809740` → `0x809750`).
- The address shifts are consistent with a different calibration's data layout, not a different architecture.

## 5. Functional implications

- Call-graph structure is highly conserved (shared callees, similar fan-in/fan-out).
- Differences are concentrated in function bodies and data references, not control flow.
- No evidence that 6BU uses a different sensor/actuator processing architecture.
- 6BU differing bodies are `IDENTIFIED` as M32R (body comparison).

## 6. Unknowns

- Whether the address shifts reflect different calibration values or different RAM layouts.
- Whether the 8 low-identity bodies are boundary artefacts or genuine routine differences.
- Whether any function's semantics differ between variants.
