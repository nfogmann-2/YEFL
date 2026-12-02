# 81,984-Byte Image Pair Analysis

**Date:** 2026-12-02  
**Images:** `VX1100` and `VX1100_2` (both 81,984 bytes)  
**Status:** `UNKNOWN` — no interpretation is confirmed.

## 1. Basic facts

| Measure | `VX1100` | `VX1100_2` |
| --- | --- | --- |
| Size | 81,984 bytes | 81,984 bytes |
| SHA-256 | `F1CE8FA1…85E131` | `64B75BCF…D6C50` |
| Shannon entropy | 7.9975 | 7.9975 |
| Distinct byte values | 256 | 256 |
| Standard magic number | none | none |

Both files are near-uniform, high-entropy byte streams. All 256 byte values occur with nearly equal frequency (≈320 occurrences each).

## 2. Shared regions

| Region | Offset range | Length | Notes |
| --- | --- | --- | --- |
| Shared prefix | `0x00000` – `0x00009` | 10 bytes | `a5 3b fb 19 ac 26 45 a2 e9 75` |
| Shared run | `0x0000C` – `0x00046` | 59 bytes | Contains a repeating 4-byte pattern `16 8b 45 a2` (9 cycles) |
| Shared suffix (trailer) | `0x13E57` – `0x13FFF` | 489 bytes | Identical in both files |
| Differing region | `0x0000A` – `0x13E56` | 80,927 bytes | 80,927 differing bytes |

The first difference is at offset `0x0A`; the last difference is at offset `0x13E56`.

## 3. Difference structure

- Number of differing byte positions: **80,927** (98.7% of the file).
- Of the 80,926 gaps between consecutive differing positions, 80,430 are single-byte gaps (gap size 1) and 491 are size 2; there is one gap of 60 bytes (the shared run above) and 4 gaps of size 3.
- The XOR of the two files has entropy 7.9869 and contains 255 distinct values with near-uniform frequency — i.e. the differences are themselves near-random.
- No printable runs of length ≥ 6 appear in the XOR stream (146 short runs, all random-looking).

## 4. Hypotheses tested

| Hypothesis | Test | Result |
| --- | --- | --- |
| Standard container (zip/pdf/png/elf/…) | Magic-number check against the first bytes | **Rejected** — no known magic. |
| zlib / raw-deflate compression | `zlib.decompress` and raw-deflate (`-15`) | **Rejected** — invalid header / code lengths. |
| Shared repeating keystream (period ≤ 4096) | Autocorrelation of one image | **Rejected** — agreement ≈ 1/256 for all tested periods (4 … 4096). |
| Two-time pad with structured plaintext | Printable-run scan of `A XOR B` | **Not supported** — only short random runs. |
| Fixed trailer / footer | Last 489 bytes identical in both files | **Consistent** — a fixed trailer is plausible but unproven. |

## 5. Candidate (unverified) interpretations

1. **Encrypted payloads.** The near-uniform byte distribution, failed decompression, and absence of periodicity are all consistent with encryption. The shared prefix/suffix could be an unencrypted container header/footer. This is a hypothesis, not a finding — no key or algorithm is known.
2. **Genuinely random data.** The files could be random test vectors or padding. Entropy alone cannot distinguish this from encryption.
3. **Shared keystream segment.** The 59-byte identical run with a repeating 4-byte pattern (`16 8b 45 a2`) is consistent with a keystream segment reused over zero/constant plaintext in both files, but this is speculative.

## 6. What is NOT established

- No encryption algorithm, key, or IV has been identified.
- No plaintext has been recovered.
- No container format has been identified.
- The shared 489-byte suffix has not been shown to be a footer (it could be coincidental or a fixed-keystream artefact).
- The 10-byte prefix has not been shown to be a magic number.

## 7. Confidence

| Claim | Confidence |
| --- | --- |
| Both files are 81,984 bytes and high-entropy (≈7.9975) | `VERIFIED` |
| They share a 10-byte prefix, a 59-byte run, and a 489-byte suffix | `VERIFIED` |
| They differ in 80,927 bytes with near-uniform XOR | `VERIFIED` |
| Standard compression is not used (zlib/raw-deflate fail) | `VERIFIED` |
| They are encrypted payloads | `UNKNOWN` (hypothesis only) |
| They are random data | `UNKNOWN` (hypothesis only) |
| Content or purpose | `UNKNOWN` |

## 8. Recommendations

- Do not attempt brute-force decryption without a candidate algorithm.
- If a candidate container format is ever identified, re-examine the shared prefix/suffix as header/footer fields.
- Keep these files separate from the 512 KiB firmware workstream; they are not ECU code.

## 9. Provenance

- Source files: `C:\Users\NFogmann\Documents\DUMPS\VX1100` and `VX1100_2` (read-only, unchanged).
- Hashes verified: `F1CE8FA1…85E131` and `64B75BCF…D6C50`.
- Analysis performed locally; no data uploaded.
- Analysis scripts (temporary, under `%TEMP%`): `analyze81k.py`, `analyze81k2.py`, `analyze81k3.py`, `analyze81k4.py`, `analyze81k5.py`.
