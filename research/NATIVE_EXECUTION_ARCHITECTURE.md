# Native Execution Architecture (Phase 4)

**Date:** 2026-12-02

## Package: `yefl/native/`

- `exceptions.py` — NativeError, UnsupportedInstruction, UnknownMemoryAccess, AlignmentError.
- `registers.py` — CPUState (regs[16], pc, psw, cr[8], acc).
- `decoder.py` — `decode(data, addr) -> Decoded | None`.
- `executor.py` — `execute_one(state, bus, ins)`.
- `memory.py` — MemoryBus, MemoryRegion, MemoryAccess.
- `trace.py` — Trace, TraceEvent.
- `loader.py` — load_firmware (read-only, SHA-256 verify).
- `peripheral.py` — Peripheral interface.
- `session.py` — NativeSession orchestration.
- `__init__.py` — public exports.

## Memory region confidence

Every region is CONFIRMED / CANDIDATE / EXPERIMENTAL / UNKNOWN. Unknown accesses default to "stop" policy; configurable return_zero / return_configured (experimental, logged).

## Reset configuration

Explicitly documented and configurable: reset_pc, reset_sp, unknown_policy. Defaults are experimental and derived from Renesas M32100 release notes, not verified for this ECU.