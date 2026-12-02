# x32dbg Manual Analysis Guide (Phase 25/26)

**Date:** 2026-12-03

## Objective

Identify the YDS.exe function that calls ReadFile on DB files, and trace the
resulting buffer through the parser.

## Setup

1. Launch x32dbg: `C:\Users\NFogmann\AppData\Local\Microsoft\WinGet\Packages\x64dbg.x64dbg_Microsoft.Winget.Source_8wekyb3d8bbwe\release\x32\x32dbg.exe`
2. Open `C:\Program Files\YDS\YDS.exe` (File -> Open).
3. YDS.exe will start; let it initialize.

## Breakpoint on ReadFile

1. In x32dbg, go to Symbols tab, find `kernel32.ReadFile` (or `KERNEL32.ReadFile`).
2. Set a breakpoint (F2) on `ReadFile`.
3. Run (F9) until YDS calls ReadFile on a .dbf file.
4. When breakpoint hits, inspect:
   - Call stack (to identify the calling function in YDS.exe).
   - Registers: the 2nd arg (ECX/stack) is the buffer pointer, 3rd arg is bytes to read.
   - After ReadFile returns, the buffer contains the DB file contents.

## Identify the caller

- Note the return address (on stack). This is the YDS function that called ReadFile.
- Use Ghidra to analyze that function (address - module base = RVA).
- YDS.exe base address: check in x32dbg (usually 0x00400000).

## Trace the buffer

- Set a memory breakpoint on the buffer address (hardware breakpoint, read/write).
- Run until the buffer is accessed by a parser function.
- Note the function address and correlate with Ghidra.

## Key functions to investigate

- 0x0040FE90 (constructor, registry paths)
- 0x004A7B90 (DB init, path construction)
- 0x0046EA70 (registry path resolver)

## Expected outcome

Identify the function that calls ReadFile and the buffer address, then trace
through Ghidra to find the record parser.