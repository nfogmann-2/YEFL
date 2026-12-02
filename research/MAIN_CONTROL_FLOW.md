# Main Control Flow (Phase 11)

**Date:** 2026-12-02

## Reachability

- Functions reachable from startup (0x200): 228 in both 6D3 and 6BU (identical sets).
- Functions with backward branches (loops) among reachable: 72 in both variants.

## Vector table

- 94 BRA entries in the 512-byte vector table.
- Only 0x200 (reset) is in the statically reachable set.
- The other 93 BRA targets are candidate interrupt handlers, not reachable via BL/call graph. They represent interrupt-driven entry points.

## Main loop

Static analysis alone cannot definitively identify a single main loop. 72 reachable functions contain backward branches. The firmware likely uses a combination of polling loops and interrupt-driven processing. Identifying the primary periodic loop requires dynamic execution or deeper call-frequency analysis.

## Interrupt architecture

93 candidate interrupt handlers identified from the vector table. Their register-save/restore patterns and called functions need individual inspection. This is a high-value next step.

## Cross-variant

Reachable sets and loop counts are identical between 6D3 and 6BU, indicating shared control-flow architecture with shifted calibration addresses.