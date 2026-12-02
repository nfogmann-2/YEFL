# M32R Correlation — `Sport.MPC` (6BU-8591A-00)

**Date:** 2026-12-02  
**Firmware:** `FW-5675CD818B25`  
**Source:** `C:\Users\NFogmann\Documents\DUMPS\Sport.MPC`  
**SHA-256:** `5675cd818b258300e1759bf1fc6db008bea6b342c7d9e85330051062463a70dc`  
**Result:** instruction set `IDENTIFIED` as M32R big-endian; exact MCU `UNKNOWN`; memory map `CANDIDATE`; native emulation blocked.

## Why this run was necessary

`Sport.MPC` had never been through the guarded correlation used for `VX1100.MPC`. Its embedded identifier is `6BU8591A00` at `0x3FF64` (public match: `6BU-8591A-00`, a later Yamaha VX1100 ECU assembly), so it is a different part number and cannot inherit the earlier result by assumption.

## Setup

| Property | Value |
| --- | --- |
| Processor / language | `m32r:2:default` (isolated `ripnet/ghidra-m32r` module) |
| Ghidra | 12.1.4, headless, `-analysisTimeoutPerFile 120` |
| Loader base | `0x0` |
| Targets | 21 explicit + vector-derived addresses |
| Guard | `--acknowledge-unverified` |
| Raw inventory confidence | `UNKNOWN` (by design) |
| Output | `workspace/reports/ghidra_FW-5675CD818B25_1796175492.json` |
| Stored analysis | SQLite `ghidra_inventory`, source SHA-256 recorded in metadata |

## Independent verification that the right image was analysed

| Check | Sport | VX1100.MPC |
| --- | --- | --- |
| Inventory metadata `source_sha256` | `5675cd81…70dc` | `f1abd4c9…0929` |
| Inventory timestamp (UTC) | 2026-12-02T01:38:27 | 2026-12-02T01:05:20 |
| Ghidra functions | 663 | 657 |
| Export instructions | 20,000 (capped) | 20,000 (capped) |
| `PUSH R14` in sample | 191 | 192 |
| `RET` in sample | 358 | 353 |

The differing totals and timestamps show this is a separate analysis, not a reused payload.

## Structural correlation

| Metric | Sport (6BU) | VX1100.MPC (6D3) |
| --- | ---: | ---: |
| `BRA` words in first 512 B | 94/128 | 94/128 |
| In-image `BRA` targets | 94/94 | 94/94 |
| Distinct `BRA` targets | 78 | 78 |
| Pointer candidates | 31 | 31 |
| Reset entry | `0x0 -> BRA 0x000200` | `0x0 -> BRA 0x000200` |
| Reset sequence length | 14 instructions | 14 instructions |
| Vector targets starting `PUSH R14` | 14 | 14 |
| Complete `PUSH`/`RET` bodies | 6 | 6 |
| Correlation confidence | `IDENTIFIED` | `IDENTIFIED` |

The decoded reset sequence is the same coherent startup shape in both images: clear `PSW`, write `0x800004`, load `SPI` with `0x807f54`, seed `0x807ff4`/`0x807ff8`, load `FP` with `0x808000`, then call and loop.

## Important caveat

The first `0x22E` bytes of the two images are byte-identical; the first difference is at file offset `0x22E`. The vector table and startup code therefore reside in a **shared prefix**, so this run does not independently prove that the *differing* 6BU code bodies are M32R. It proves that:

- the 6BU image uses the same M32R-compatible boot/vector layout as the 6D3 image;
- its own Ghidra inventory, built from its own bytes, produces 663 functions and the same prologue/call patterns in the analysed targets;
- family-level M32R support is consistent across the two part numbers.

The exact MCU, full memory map, and peripheral assignment remain `UNKNOWN`/`CANDIDATE`. This caveat was resolved on 2026-12-02 by `research/M32R_BODY_COMPARISON.md`, which compares the differing bodies directly and raises their confidence to `IDENTIFIED`.

## Confidence

| Claim | Confidence |
| --- | --- |
| `Sport.MPC` uses M32R-family big-endian instruction encodings | `IDENTIFIED` |
| `Sport.MPC` is a 6BU-8591A-00 VX1100 ECU image | `IDENTIFIED` (embedded string + public catalogue match) |
| The 6BU and 6D3 images share the boot/vector prefix | `VERIFIED` (byte-identical through `0x22D`) |
| The differing 6BU code is M32R | `IDENTIFIED` — the shared prefix is not the evidence; the body comparison in `research/M32R_BODY_COMPARISON.md` is |
| Exact MCU and memory map | `UNKNOWN` / `CANDIDATE` |

## Reproduction

```powershell
python -m yefl --json ghidra verify-m32r
python -m yefl --json ghidra analyze FW-5675CD818B25 `
  --processor m32r:2:default `
  --use-vector-targets `
  --acknowledge-unverified
python -m yefl --json architecture identify FW-5675CD818B25
```

## Follow-up

- Cross-check the decoder with a second independent implementation (not the same SLEIGH module).
- Compare function bodies outside the shared `0x22E` prefix, not only vector targets.
- Keep `Sport.MPC` labelled 6BU; do not fold it into 6D3 memory-map claims.
