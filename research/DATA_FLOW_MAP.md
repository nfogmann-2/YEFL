# Data Flow Map (Phase 11)

**Date:** 2026-12-02

## Candidate global variables

Derived from memory-reference analysis (0x80xxxx region). Top accessed addresses are
calibration/state storage accessed via FP (frame pointer, base 0x808000).

- 0x809744-0x80975C: calibration/counter block accessed by init function (0xD3A4/0xD750).
- 0x804xxx: byte flags accessed by 0x24BC (init routine).
- 0x80812A, 0x80815A: accessed by 0x36C and 0xC2F0.

## Producer-consumer

- Init (0xD3A4) reads 0x809744, writes 0x809746/0x809748/0x80974A/0x80974C.
- 0x24BC reads/writes 0x804xxx flags, called from 0x1934.
- 0x36C reads 0x809740/0x80973E and 0x80812A; called from 0x1074.

## Cross-variant

Calibration addresses shifted by +0x10 in 6BU (0x809744->0x809754). Structure identical.

## Confidence

All variable interpretations are CANDIDATE. No physical units or meanings assigned.