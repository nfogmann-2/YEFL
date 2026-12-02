# Firmware Memory Map — Observed Regions

**Date:** 2026-12-02  
**Tool:** `tools/m32r_memory_access.py` → `workspace/reports/m32r_memory_access.json`  
**Confidence:** `CANDIDATE`/`UNKNOWN`. No verified memory map exists.

## 1. Method

Memory accesses are extracted from the sampled Ghidra instruction stream (first 20,000 rows per image). Read/write type and width are derived from the mnemonic. Addresses are grouped into 4 KB blocks. Only `read`/`write` instructions contribute to counts; `ADD3`/`LD24` address computations are recorded separately in the call-graph report.

## 2. Summary

| Measure | 6D3 | 6BU |
| --- | ---: | ---: |
| Total accesses (read+write) | 8,079 | 8,037 |
| Reads | 2,050 | 2,070 |
| Writes | 1,741 | 1,730 |
| Distinct addresses | 670 | 668 |
| High addresses (≥0x800000) | 669 | 667 |
| Functions with accesses | 304 | 308 |
| 4 KB regions | 51 | 52 |

## 3. Observed high-address regions (6D3)

| Region (4 KB block) | Distinct addresses | Reads | Writes | Functions |
| --- | ---: | ---: | ---: | ---: |
| `0x800000` | 2 | 0 | 0 | 4 |
| `0x804000` | 199 | 671 | 722 | 148 |
| `0x805000` | 4 | 15 | 14 | 2 |
| `0x807000` | 3 | 0 | 0 | 1 |
| `0x808000` | 247 | 740 | 579 | 140 |
| `0x809000` | 255 | 620 | 424 | 82 |
| `0x80A000` | 1 | 0 | 0 | 2 |
| `0x80B000` | 1 | 3 | 2 | 2 |

6BU is nearly identical (52 regions, 668 distinct addresses).

## 4. Top addresses (6D3)

| Address | Refs | Likely role (candidate) |
| --- | ---: | --- |
| `0x8042FC` | 99 | frequently accessed flag/state byte |
| `0x8042FE` | 97 | frequently accessed flag/state byte |
| `0x804224` | 63 | frequently accessed |
| `0x804101` | 55 | — |
| `0x804230` | 48 | — |
| `0x804226` | 46 | — |
| `0x809168` | 40 | table region |
| `0x8095D8` | 39 | table region |

## 5. Classification

- `0x804000`–`0x804FFF`: heavily read/written, many functions → candidate RAM/state/flags.
- `0x808000`–`0x808FFF`: heavily read/written → candidate RAM/state.
- `0x809000`–`0x809FFF`: read-heavy, fewer functions → candidate calibration tables / state.
- `0x807000`–`0x807FFF`: sparse (stack/context save at `0x80BFF8` is in `0x80B000`).
- `0x800000`–`0x800FFF`: 2 addresses, 0 reads/writes (compute-only) → candidate.

**None of these classifications is verified.** No service manual publishes an ECU memory map.

## 6. Limitations

- Only sampled instructions (first 20,000 rows).
- Function boundaries are heuristic.
- Register-indirect accesses (`@R0`) are not resolved to addresses.
- No alias analysis.
- 6D3 and 6BU are analyzed independently; address shifts suggest different data layouts.
