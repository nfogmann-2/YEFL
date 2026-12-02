# Candidate Function Cross-Variant Comparison

**Date:** 2026-12-02  
**Functions:** `0x036C`, `0xD9A0`, `0x24BC` (6D3 and 6BU)  
**Result:** Structurally conserved; constants identical; no sensor correlation established.

## 1. Method

For each candidate function, the sampled Ghidra instruction stream was extracted
for both firmware variants. The instruction count, high-address reference count,
and LDI/ADDI/CMPI constant sets were compared.

## 2. Results

| Function | 6D3 instrs | 6BU instrs | 6D3 high refs | 6BU high refs | Constants identical? |
| --- | ---: | ---: | ---: | ---: | --- |
| `0x036C` | 439 | 439 | 20 | 20 | yes |
| `0xD9A0` | 1096 | 5 (sampling gap) | 17 | 0 | n/a (6BU not sampled) |
| `0x24BC` | 278 | 278 | 29 | 29 | yes |

Notes:
- `0x036C` and `0x24BC` have identical instruction counts and high-address
  reference counts in both variants, and identical constant sets. The constants
  are small indices/loop bounds (`0x0`–`0x6`, `-0x2`, `-0x6`, `0x100`,
  `0x14`, `0x2002`, `0x2010`, `0x2020`), not physical sensor values.
- `0xD9A0` in 6BU has only 5 sampled instructions (sampling gap in the Sport
  inventory), so a direct comparison is not possible from the sampled stream.
  The function exists in both (shared entry, body_size 3186 vs 3194) and the
  address shifts are consistent with a calibration difference.

## 3. Interpretation

- The two variants use the same function structure and the same small constants
  at these entries, consistent with shared code rather than variant-specific
  sensor processing.
- No ADC-read idiom, documented sensor threshold, or actuator-drive pattern is
  visible in the sampled disassembly.
- The constants are indices and loop bounds, not physical values, so they cannot
  be matched to documented sensor specifications.

## 4. Conclusion

The candidate functions are structurally conserved between 6D3 and 6BU. No
sensor/actuator/pin correlation was established. All correlations remain
`UNKNOWN`. The candidate status of these functions is unchanged.

## 5. Evidence

- Firmware: `VX1100.MPC` (FW-F1ABD4C9AC6B), `Sport.MPC` (FW-5675CD818B25).
- Ghidra inventories (isolated `ripnet/ghidra-m32r` module).
- Independent decoder cross-check (39,347 rows, 0 disagreements).
- Analysis scripts: `fw_candidates2.py`, `fninspect.py` (temporary, under `%TEMP%`).
