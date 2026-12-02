# Interrupt Behavior (Phase 13)

**Date:** 2026-12-02

## 0x240 — Interrupt dispatcher

- Saves R0-R14 (all registers).
- Reads 0x804004 (LDUB) into R10 (saves old flag).
- Reads a halfword from 0x804000 (LDUH), then LD R1,@R0 (loads a function pointer).
- Reads 0x804004 again into R2, stores R2 to 0x804004 (clears/re-arms flag).
- Calls JL R1 (indirect call through pointer at 0x804000) — dispatches to a handler.
- Restores IE bit (clears bit 6 in PSW), restores PSW and BPC, pops all registers, RTE.

Conclusion: 0x240 is an interrupt dispatcher using a function pointer at 0x804000 and a flag at 0x804004. STRONGLY_SUPPORTED.

## 0x2A0 — Fault/error handler

- Saves R0-R7, R14.
- Disables interrupts (clears IE bit in PSW).
- Calls 0x199C which clears a block of 0x804xxx memory (zeros), then spins in an infinite loop (BRA 0x19EC).
- Restores registers, RTE.

Conclusion: 0x2A0 appears to be a fatal-error handler: disable interrupts, clear state, halt. STRONGLY_SUPPORTED. It does NOT call any normal processing; it is not a periodic task.

## Shared state

- 0x804000: function pointer (dispatch target).
- 0x804004: flag/counter accessed by 0x240.
- 0x8042xx, 0x804720: cleared by 0x199C.

## Cross-variant

Identical structure in both 6D3 and 6BU.