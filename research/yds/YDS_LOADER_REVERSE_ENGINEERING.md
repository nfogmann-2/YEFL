# YDS Loader Reverse Engineering (Phase 16)

**Date:** 2026-12-02

## Key finding

YDS.exe imports `SESPEC.DLL` (located at `InstImage\DB\Comm\SESpec.dll`).
This DLL is the likely database engine. Full reverse engineering of SESPEC.DLL
requires a disassembler (Ghidra/IDA).

## YDS.exe imports

ADVAPI32, COMCTL32, GDI32, KERNEL32, OLEAUT32, RICHED32, SESPEC.DLL,
SHELL32, USER32, WINMM, comdlg32, ole32, oledlg, user32.

## DB file paths in YDS.exe

YDS.exe contains literal paths: `\DB\Comm\SEITEM.DBF`, `\DB\Comm\SEBIT.DBF`, etc.
and `\DB\Comm\SESPEC.DLL`. The application loads DB files from a `\DB\...`
relative path (likely under the install directory).

## SESPEC.DLL

- PE DLL, 59,904 bytes. Exports unknown (not yet inspected).
- Likely contains the proprietary DB parser.

## Next steps

- Use Ghidra to analyze SESPEC.DLL exports and functions.
- Identify DB-open and record-read functions.
- Trace header parsing and record decoding.