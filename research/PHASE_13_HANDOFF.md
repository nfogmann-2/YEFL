# Phase 13 Handoff

**Date:** 2026-12-02

## Key findings

- 0x240 is an interrupt dispatcher: saves all registers, reads a function pointer from 0x804000, calls it (JL R1), restores context, RTE. Uses 0x804004 as a flag.
- 0x2A0 is a fault/error handler: disables interrupts, calls 0x199C (clears 0x804xxx state then spins in infinite loop BRA 0x19EC), restores, RTE. Not a periodic task.
- 0x199C is a fatal-error clear-and-halt routine.

## Behavioral progress

- First interrupt-related behavioral path reconstructed: interrupt dispatch via function pointer + fatal-error halt.
- No sensor/control/diagnostic path yet confirmed.

## Remaining unknowns

- What triggers 0x240 vs 0x2A0 (which interrupt sources).
- The dispatch pointer at 0x804000 (set during init; value unknown).
- Main periodic loop not identified.
- Sensor/control/diagnostic paths unknown.

## Next steps

- Trace 0x804000 initialization to find the dispatch target.
- Investigate the 47 differing function bodies for behavioral differences.
- Native execution of 0x240 with synthetic state to observe dispatch.