# Phase 20 Handoff

**Date:** 2026-12-03

## Summary

Phase 20 continued the YDS/SESPEC reverse-engineering investigation. The
architecture is now understood at a high level: YDS.exe performs file I/O and
registry-based path resolution; SESPEC.DLL is a processing library (152
functions, CRT-based, no named exports, no DB path strings).

## Key findings

- 0x0040FE90 (YDS.exe): constructor reading registry DataPath/DBPath.
- SESPEC.DLL: 152 functions, 52 imports, no named exports, no file I/O imports.
- DB files: proprietary format, header starts with filename + build tag + SE marker + hex + index byte.
- No DB records decoded. No knowledge extracted.

## Technical blocker

Full SESPEC reverse engineering requires manual function-by-function analysis
in Ghidra. The DB format is proprietary and undocumented. Automated string/API
analysis has reached its limit — the actual parsing logic is in compiled code
with no symbols. This is a long-term research effort requiring extensive manual
reverse engineering.

## Remaining unknowns

- DB header field semantics (confirmed by code).
- Record structure and decoding.
- SESPEC function-to-YDS call mapping.
- No parameter/DTC/ECU data extracted.

## Next steps

- Manual Ghidra analysis of SESPEC functions (start with those called by YDS.exe).
- Identify YDS.exe call sites into SESPEC via import/ordinal resolution.
- Trace DB file read -> SESPEC call chain.
- This requires interactive reverse engineering beyond automated tooling.