# Native Execution Differential — 6D3 vs 6BU

**Date:** 2026-12-02

Tool: `tools/native_diff.py` compares traces under a given policy and limit.

## Results (STRICT_STOP, limit 20)

- Shared prefix: 7 instructions (reset vector + startup through the BL at 0x22C).
- First divergence: none in the shared prefix; both stop at 0x800004.
- Init function entry differs: 0xD3A4 (6D3) vs 0xD750 (6BU).

## Interpretation

The first unknown hardware access is identical in both variants. No variant-specific
peripheral difference is observable at this execution depth. Deeper comparison
requires experimental policy (return_zero/return_configured) and is not equivalent
to verified execution.