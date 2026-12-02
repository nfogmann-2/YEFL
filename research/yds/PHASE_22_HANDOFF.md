# Phase 22 Handoff

**Date:** 2026-12-03

## Summary

Phase 22 continued the YDS/SESPEC reverse-engineering investigation. Despite extensive
automated analysis (Ghidra function enumeration, string search, PE import analysis,
decompilation of key functions), the proprietary YDS database format remains undecoded.

## Key findings (cumulative)

- YDS.exe 0x0040FE90: constructor reading registry DataPath/DBPath.
- YDS.exe 0x004A7B90: DB init function, constructs DB file paths, calls 0x0040FE90.
- SESPEC.DLL: 152 functions, no named exports, no DB path strings, CRT-based.
- DB file paths are in YDS.exe, not SESPEC.DLL.
- DB format: proprietary (not dBASE). Header: filename + build tag + SE marker + hex + index byte.
- YDS manual: 21 Data Logger display parameters extracted.
- 6D3 identifier: 6D38591AB0 (firmware) vs 6D38591AA0 (YDS manual) — distinct.

## Technical blocker

Full reverse engineering of the DB format requires manual function-by-function
analysis in Ghidra. The parsing logic is in compiled code with no symbols.
Automated string/API analysis has exhausted its utility. The actual file read →
buffer → parser → field extraction chain has not been traced.

This is a long-term research effort requiring interactive reverse engineering
beyond automated tooling.

## Remaining unknowns

- DB header field semantics (code-confirmed).
- Record structure and decoding.
- SESPEC function-to-YDS call mapping.
- No parameter/DTC/ECU data extracted from DB files.

## Next steps

- Interactive Ghidra analysis of YDS.exe call graph around 0x004A7B90.
- Identify file-open (CreateFile/fopen) call sites.
- Trace DB read → buffer → processing function chain.
- This requires manual reverse engineering.