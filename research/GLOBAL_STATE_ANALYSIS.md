# Global State Analysis (Phase 12)

**Date:** 2026-12-02

## Candidate global variables

- 0x809744-0x80975C: calibration/counter block (init function).
- 0x804xxx (0x80423D, 0x804401, 0x804409): byte flags (0x24BC).
- 0x80812A, 0x80815A: accessed by 0x36C, 0xC2F0.
- 0x807F54: initial stack pointer (SPI).
- 0x807FF4/0x807FF8: pointer slot.
- 0x808000: frame pointer base.

## Lifecycle

All are FP-relative (base 0x808000). Initialized during startup/init. Readers/writers identified via memory-ref scan. Exact producer-consumer relationships partially reconstructed (see FUNCTION_CHAIN_24BC.md).

## Confidence

All interpretations CANDIDATE. No physical units or meanings assigned. Cross-variant: addresses shifted by +0x10 in 6BU for calibration block.