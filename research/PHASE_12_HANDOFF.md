# Phase 12 Handoff

**Date:** 2026-12-02

## Summary

Phase 12 reconstructed interrupt vector analysis (2 credible handlers: 0x240, 0x2A0),
loop analysis (72 functions), function chain (init->0x24BC->0x36C), global state,
and cross-variant architecture. Sensor/control/diagnostic paths remain partially
reconstructed (UNKNOWN/CANDIDATE).

## Key findings

- 94 vector entries, 2 contain RTE (0x240 full-save, 0x2A0 partial-save+IE-clear).
- 228 reachable functions, 72 with loops, identical across variants.
- Init function structurally identical with shifted calibration addresses.
- No sensor/control/diagnostic routine confirmed.

## Remaining unknowns

- Main periodic loop not definitively identified.
- Sensor processing chain not reconstructed.
- Control output logic not reconstructed.
- Diagnostic logic not correlated with DTCs.
- 0x800004 role (CANDIDATE).

## Next steps

- Deeper static analysis of the 47 differing function bodies.
- Native execution of init under experimental policy to observe memory accesses.
- Correlate manual diagnostic procedures with candidate routines.