# Tools

## `inspect_dumps.py`

Read-only exploratory inspector used during Phase 0. It reads files from the protected corpus and writes observations only to `workspace/reports/dump_inspection.json`.

## `downloads/`

Large downloaded archives. Git-ignored.

Current archive: `ghidra_12.1.4_PUBLIC_20260921.zip`  
SHA-256: `DDAC49F903DA9D5BAC833E5CC79395098B9C33CFD3279BE5F31BD00387D2D4DB`

## `ghidra/`

Extracted Ghidra distribution. Git-ignored. Detected by `python -m yefl ghidra status`.

## `ghidra_scripts/`

Project-authored scripts:

- `YEFL_ExportInventory.java` — exports a small JSON inventory with memory blocks, functions, symbols, defined data, and explicit `UNKNOWN` confidence markers. It does not assert that disassembly is correct.
