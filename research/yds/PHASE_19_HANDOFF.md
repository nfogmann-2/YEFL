# Phase 19 Handoff

**Date:** 2026-12-02

## Summary

Ghidra decompilation of YDS.exe function 0x0040fe90 (referenced by all DB file path strings)
revealed it is a constructor/initializer that reads Windows registry keys
("Melcohime\\YDS\\English", "System\\DataPath", "System\\DBPath") to locate DB files.
It allocates buffers and sets up internal structures. It does NOT directly call SESPEC.

## Key findings

- 0x0040fe90: constructor, reads registry DataPath/DBPath, sets up DB file paths.
- DB file paths are constructed from registry-configured base directories.
- SESPEC.DLL is imported but the actual call sites are in other functions.
- No DB record decoding achieved yet.

## Remaining unknowns

- Which YDS functions call SESPEC.
- SESPEC function semantics.
- DB header/record format.
- No knowledge extracted.

## Next steps

- Find YDS functions that call SESPEC exports (ordinal or by name).
- Trace the DB file read -> SESPEC call chain.
- This requires analyzing YDS.exe's call graph around 0x40fe90 and related functions.