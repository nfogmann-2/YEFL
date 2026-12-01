# Development Log

## 2026-12-01 — Phase 0 discovery

- Inspected protected corpus: `Sport.MPC`, `VX1100`, `VX1100.MPC`, `VX1100_2`, `VX1100_burnt`.
- Calculated SHA-256 values; found one exact duplicate pair: `VX1100.MPC` and `VX1100_burnt`.
- Audited host OS, CPU, RAM, disks, language runtimes, and tool availability.
- Saved byte/entropy/string observations to `workspace/reports/dump_inspection.json`.
- Decided to locate the project outside the protected corpus at `C:\Users\NFogmann\Documents\YEFL`.

## 2026-12-01 — Core implementation

- Created Python package modules for paths, hashing, BIN/Intel HEX/S-record parsing, entropy, strings, comparisons, vector heuristics, SQLite persistence, corpus import, analysis storage, reporting, and environment inspection.
- Created `yefl/cli.py` with CLI-first commands and JSON output.
- Added synthetic firmware fixtures and generator for deterministic parser/analysis tests.
- Added unit/integration tests for formats, binary primitives, database behaviour, corpus scanning, safe patch/restore, CLI exit codes, and Ghidra guards.

## 2026-12-01 — Test corrections

- Fixed Intel HEX EOF record handling and extended linear address base calculation.
- Fixed S-record checksum calculation.
- Fixed duplicate grouping so byte-identical paths under one hash are reported as duplicates.
- Fixed revision relation result schema and shared-prefix detection.
- Fixed vector selection so 16-bit attempts are retained but not chosen as primary.
- Fixed tests to account for JSON-encoded database fields and UTF-16LE string boundaries.
- Result: 24 tests pass.

## 2026-12-01 — Real corpus analysis

- Ran `corpus scan` against the protected source directory without modifying originals.
- Indexed 5 files as 4 unique firmware records; generated corpus Markdown/JSON/CSV reports.
- Ran `firmware analyze` and `architecture identify` for all unique records.
- Observed 52/128 plausible 32-bit big-endian vector-like entries in the 512 KiB images and 0/128 in the 81,984-byte images.
- Added a `CANDIDATE` M32R-family hypothesis based on public aftermarket 512 KB/6D3 evidence plus local image characteristics; global architecture result remains `UNKNOWN`.
- Updated analysis to report non-fill repeated quadgrams rather than only `FFFFFFFF`.

## 2026-12-01 — Public research and Ghidra

- Completed public-only research on 6D3 fitment, ECU supplier, M32R-family context, memory-size evidence, and Ghidra processor support.
- Downloaded Ghidra 12.1.4 and verified headless analyzer operation on a synthetic fixture only.
- Created `tools/ghidra_scripts/YEFL_ExportInventory.java` and `yefl/ghidra.py`.
- Added `ghidra status`, `ghidra verify-synthetic`, and guarded `ghidra analyze` CLI commands.
- Confirmed bundled Ghidra has no core M32R processor module.

## 2026-12-01 — Documentation and repository hygiene

- Added `AGENTS.md`, `PROJECT_STATUS.md`, `NEXT_TASK.md`, `DECISIONS.md`, `KNOWN_ISSUES.md`, `RESEARCH_INDEX.md`, `RESOURCE_MANAGEMENT.md`, and refreshed `README.md`.
- Added `.gitignore` for generated databases/reports and large tool downloads.
- Installed Git 2.56.1 via winget for version control.
- Rechecked protected source hashes after all operations; all five hashes remain unchanged.
- Initialized the Git repository and created commit `b0dfd09` with 43 project files.
