# Interrupt Vector Analysis (Phase 12)

**Date:** 2026-12-02

## Vector table

- 94 BRA entries, all in-image.
- 78 unique targets.
- 16 targets are discovered function entries.
- 2 targets contain RTE (return-from-interrupt): 0x240 and 0x2A0.

## Credible interrupt handlers

### 0x240 — full context save
Saves R0-R14 (13 registers) then presumably dispatches. Likely the main
interrupt entry / context-switch handler.

### 0x2A0 — partial save + IE clear
Saves R0-R7, R14; clears IE bit (LDI R1,#-0x41; AND R0,R1). Likely a
nested or lower-priority handler that disables further interrupts.

## Other 76 targets

Likely mid-function entry points or invalid. Not yet classified as handlers.
Each needs individual inspection. Most are probably not independent handlers.

## Cross-variant

Identical vector structure in both 6D3 and 6BU (94 entries, same targets).

## Confidence

- 0x240 and 0x2A0 as interrupt handlers: STRONGLY_SUPPORTED (RTE + register save).
- Other 76 targets: UNKNOWN/CANDIDATE.