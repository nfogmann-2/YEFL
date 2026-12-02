# Phase 23 Handoff

**Date:** 2026-12-03

## Summary

Phase 23 continued manual Ghidra reverse engineering of YDS.exe. Function 0x0046EA70
was identified as a registry-based path resolver: reads a registry value (HKEY 0x80000002
= HKEY_LOCAL_MACHINE) for a given path, stores the handle; falls back to a default
path (lstrcpyA) on failure. 0x0046EA00 initializes the "Software\\..." registry key
string. 0x004798F0 is a larger init function with vtable dispatch.

## Key findings

- 0x0046EA70: registry path resolver (reads HKEY_LOCAL_MACHINE registry value).
- 0x0046EA00: registry key string initializer.
- 0x004798F0: object initialization with virtual function calls.
- These are part of the DB path resolution chain called by 0x004A7B90.

## Remaining unknowns

- Full DB file read -> buffer -> parser chain not yet traced.
- SESPEC.DLL role not yet established.
- DB format remains proprietary and undecoded.

## Technical assessment

Manual reverse engineering of YDS.exe/SESPEC.DLL is a long-term effort. Automated
analysis has reached its limit. The parsing logic is in compiled code with no
symbols. Interactive Ghidra analysis of individual functions is required.