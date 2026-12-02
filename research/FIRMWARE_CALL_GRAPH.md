# Firmware Call Graph — 6D3 and 6BU

**Date:** 2026-12-02  
**Tool:** `tools/m32r_callgraph.py` → `workspace/reports/m32r_callgraph.json`  
**Confidence:** `FIRMWARE_CORRELATED` for direct BL edges; `CANDIDATE` for inferred relationships.

## 1. Method

Call edges are derived from `BL` instructions whose addresses fall inside a
function body (entry ≤ address < entry + body_size). Targets are checked against
the function entry set; unresolved targets are recorded (none found in the
sampled region). Only the first 20,000 sampled instructions are available, so
the graph covers functions in the `0x0000`–`0x11xxx` range.

## 2. Summary

| Measure | 6D3 (`VX1100.MPC`) | 6BU (`Sport.MPC`) |
| --- | ---: | ---: |
| Functions | 657 | 663 |
| BL edges | 626 | 620 |
| Distinct callees | — | — |
| Unresolved targets | 0 | 0 |
| Leaf functions | 481 | 487 |
| Shared entries | 187 | 187 |

All `BL` targets resolve to known function entries (100%), consistent with the
body-comparison finding.

## 3. Utility functions (high fan-in)

| Function | Size | Fan-in | Role |
| --- | ---: | ---: | --- |
| `0x0002D4` | 28 | 83 | Interrupt context save (disables interrupts, pushes PSW to software stack at `0x80BFF8`) |
| `0x0002F0` | 24 | 83 | Interrupt context restore (pops, restores PSW) |
| `0x002B9C` | 70 | 16 | Candidate utility (called from many sites) |
| `0x002BE4` | 70 | 13 | Candidate utility |
| `0x0019F0` | 18 | 10 | Bit-field helper (shifts, NOT, OR) |
| `0x003F000` | 18 | 51 (6D3) / 7 (6BU) | Unknown utility (not in sampled region) |

`0x0002D4`/`0x0002F0` are `FIRMWARE_CORRELATED` (direct instruction evidence).
The others are `CANDIDATE` or `UNKNOWN`.

## 4. High-address-access functions

Functions with the most `0x80xxxx` references:

| Function | Size | Refs | Candidate interpretation |
| --- | ---: | ---: | --- |
| `0x00D9A0` (6D3) / `0x00DD4C` (6BU) | 3186 / 3194 | 296 / 297 | Large control routine (counters, thresholds) |
| `0x00E614` / `0x00E9C8` | 2394 | 238 | Large control routine |
| `0x001F6C` | 976 | 101 | Table-driven routine |
| `0x004914` | — | 92 | — |
| `0x0024BC` | 762 | 29 | Configuration/flag initialisation |

See `research/FIRMWARE_FUNCTION_CANDIDATES.md` for details. None maps to a documented sensor.

## 5. Variant comparison (call graph)

- Shared function entries: 187 (of 657 / 663).
- Unique entries: 470 (6D3), 476 (6BU).
- BL edges: 626 (6D3) vs 620 (6BU) — nearly identical.
- Unresolved targets: 0 in both.
- Top callees are shared (11 of the top 15).

The call-graph structure is highly conserved between the two variants; differences are concentrated in function bodies and data references, not in control flow.

## 6. Limitations

- Only the first 20,000 sampled instructions are available, so functions beyond `~0x11xxx` have incomplete call edges.
- Function boundaries are Ghidra heuristics (`UNKNOWN` confidence).
- No semantic names are assigned; all functions are `FUN_...`.
- No pin-to-function correlations are established.
