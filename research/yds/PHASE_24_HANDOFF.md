# Phase 24 Handoff

**Date:** 2026-12-03

## Summary

Phase 24 performed dynamic analysis of YDS 1.33. Process Monitor captured 648,341
events. YDS.exe reads ALL DB files entirely (Offset 0, Length = full file size)
and copies them to C:\Users\Public\Documents\YDIS\DB\. Process Monitor and x32dbg
are now installed.

## Key findings

- YDS.exe reads every DB file entirely into memory during startup.
- ReadFile callers identified via Ghidra: 0x004D3AE0 (CRT read wrapper),
  0x0046EFC0 (1-byte serial read), 0x0047A4A0 (ReadFile wrapper), 0x0053A85F.
- 0x0046EBE0: serial port (COM%d) setup (CreateFileA, SetupComm, SetCommTimeouts).
- 0x0047A320: CreateFileA wrapper.
- 0x0049CE70: large init function calling constructor, DB path construction, 0x004798F0.
- 0x004798F0: object init with vtable dispatch.
- 0x004A7B90: DB init, constructs paths, calls 0x0040FE90 (constructor).

## Technical status

The DB format remains proprietary and undecoded. Full reverse engineering requires
interactive Ghidra analysis of individual functions. Automated analysis has reached
its limit.

## Remaining unknowns

- DB header field semantics (code-confirmed).
- Record structure and decoding.
- SESPEC function-to-YDS call mapping.
- No parameter/DTC/ECU data extracted from DB files.

## Next steps

- Interactive Ghidra analysis of 0x0049CE70 and its callees.
- Trace DB read -> buffer -> parser chain.
- This requires manual reverse engineering beyond automated tooling.