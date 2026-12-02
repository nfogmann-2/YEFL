# Native Execution Coverage (Phase 6)

**Date:** 2026-12-02

## Metrics

- Decoded mnemonics: 54 (matches independent cross-check scope).
- Executable mnemonics: 54 (all decoded mnemonics have executor implementations).
- Independently validated: 54 (cross-checked against Renesas manual + independent decoder + Ghidra, 39,347 rows, 0 disagreements).
- Instructions encountered in firmware (6D3 sample): 54 distinct mnemonics.
- Instructions executed during sessions: 6 (startup, before first unknown MMIO access) under STRICT_STOP; up to 100,000 under experimental return_zero policy.

## Important caveat

A single mnemonic count does not represent complete CPU coverage. M32R has 83 instructions including DSP/FPU extensions not present in this firmware. Coverage is reported per-mnemonic and per-encoding; compound addressing variants (pre/post increment) are tracked separately in the decoder.

## Init function readiness

- 0x000200 (startup): executable (stops at 0x800004 under strict policy).
- 0x00D3A4 (6D3 init): not yet executed under strict policy (blocked by 0x800004). Reachable only via experimental policy.
- 0x00D9A0: not executed.
- 0x0024BC: not executed.
These are research leads, not confirmed semantic labels.