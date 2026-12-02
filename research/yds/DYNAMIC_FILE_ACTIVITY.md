# Dynamic File Activity — YDS 1.33 (Phase 24/25)

**Date:** 2026-12-03

## Process Monitor capture

A Process Monitor capture was obtained (402 MB, 648,341 events). Filtered for
YDS.exe ReadFile operations on .dbf files.

## Key findings

1. YDS.exe reads ALL DB files entirely: 13 Comm DBs + ~40 Sys DBs + YDIS.Msg + YDSINFO.CFG + SESPEC.DLL.
2. Each ReadFile: Offset 0, Length = full file size. The entire DB is loaded into memory.
3. YDS.exe copies DB files from `C:\Program Files\YDS\InstImage\DB\` to
   `C:\Users\Public\Documents\YDIS\DB\` (CreateFile with OverwriteIf, then writes).
4. Read order: Comm DBs first (SEAct, SEAnybit, SEBit, ...), then Sys DBs (SE0000-SE0018, SE1000-SE1010).
5. SESPEC.DLL is also read (loaded as a DLL).

## Next step

Use x32dbg to set a breakpoint on ReadFile, filter by YDS.exe process, and
capture the call stack to identify the calling function. Then correlate with
Ghidra static analysis.