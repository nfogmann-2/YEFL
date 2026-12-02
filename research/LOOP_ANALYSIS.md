# Loop Analysis (Phase 12)

**Date:** 2026-12-02

## Summary

- 72 reachable functions (out of 228) contain at least one backward branch.
- Both 6D3 and 6BU have identical counts and address sets.

## Notable loops

- 0x000200 (startup): 1 backward branch (the BRA 0x200 at 0x230 restart loop).
- 0x00036C: 2 loops — calibration/table processing.
- 0x0008F8, 0x000C14, 0x000D8C: multiple loops — likely data processing.
- 0x001A54: 4 loops — highest loop count; candidate buffer processing.
- 0x0024BC: 2 loops — flag initialization (called from 0x1934).
- 0x002E1C: 3 loops.
- 0x003118: 2 loops.

## Classification status

All 72 are CANDIDATE loops. None has been confirmed as a periodic task,
scheduler, or main loop. Distinguishing main-loop vs init-only vs data-processing
loops requires dynamic execution or deeper call-frequency analysis.

## Cross-variant

Identical loop counts and addresses (with shifted calibration addresses).