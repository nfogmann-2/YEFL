# Yamaha ECU Firmware Lab (YEFL)

YEFL is a Windows-compatible, CLI-first laboratory for evidence-based analysis of Yamaha ECU firmware (the 6D3 / 6BU VX1100 families). It is a **static analysis and cataloguing project**: it does **not** flash, program, emulate, or communicate with an ECU, and it does not modify the protected original firmware.

## Status

YEFL has progressed through Phase 20. It now includes corpus control, static analysis, an independent M32R decoder, a native M32R execution lab (experimental), auxiliary dump analysis, Workbench GUI, and firmware reverse-engineering research. The core CLI is working and tested.

| Capability | Confidence | Notes |
| --- | --- | --- |
| Corpus indexing, hashing, duplicate detection | `VERIFIED` | 5 files, 4 unique SHA-256 hashes, 1 exact duplicate group |
| `VX1100.MPC` (6D3-8591A-B0) is M32R big-endian code | `IDENTIFIED` | Independent decoder agrees on 39,347/39,347 checked rows |
| `Sport.MPC` (6BU-8591A-00) is M32R big-endian code | `IDENTIFIED` | Own Ghidra inventory; differing bodies `IDENTIFIED` via body comparison |
| Independent M32R decoder (54 mnemonics) | `VERIFIED` (subset) | 39,347 of 40,000 sampled rows, 0 disagreements |
| 6BU/6D3 body comparison | `IDENTIFIED` | 187 shared entries, 100% `BL` landing, cosine 0.9998 |
| Exact MCU part number | `UNKNOWN` | No public teardown or board marking found |
| Full memory map / peripherals | `CANDIDATE` | Observed operands only; not hardware-traced |
| Native emulation | **Experimental** | Pure-Python M32R interpreter; strict MMIO stop policy; 205 tests passing |

Confidence labels used throughout: `UNKNOWN`, `POSSIBLE`, `CANDIDATE`, `IDENTIFIED`, `VERIFIED`.

## Safety model

1. `C:\Users\NFogmann\Documents\DUMPS` is immutable evidence. YEFL only reads and hashes it.
2. Imports catalogue a reference path; they do not copy firmware into the project.
3. Modified firmware is written only under `workspace/modified/` and is recorded with its parent SHA-256 and patch history.
4. Public research uses public material only; firmware bytes are never uploaded.
5. Native emulation is experimental (Phase 4+). See `research/NATIVE_EXECUTION_STATUS.md`.

## Quick start

Run from the project root:

```powershell
python -m yefl --json environment inspect --write
python -m yefl --json corpus scan --root 'C:\Users\NFogmann\Documents\DUMPS' --write-report
python -m yefl --json corpus list
python -m yefl --json firmware analyze FW-F1ABD4C9AC6B
python -m yefl --json architecture identify FW-F1ABD4C9AC6B
python -m yefl --json project status
```

Ghidra commands:

```powershell
python -m yefl --json ghidra status
python -m yefl --json ghidra verify-synthetic
python -m yefl --json ghidra verify-m32r
python -m yefl --json ghidra analyze FW-F1ABD4C9AC6B --processor m32r:2:default --use-vector-targets --acknowledge-unverified
```

`ghidra analyze` refuses an explicit processor unless `--acknowledge-unverified` is supplied. Even then the stored inventory is `UNKNOWN` because the processor choice is user-supplied. Architecture confidence is computed separately from vector structure, reset coherence, and function-prologue correlation.

## Commands

| Group | Commands | Purpose |
| --- | --- | --- |
| `environment` | `inspect` | Audit OS, CPU, RAM, disks, tools |
| `corpus` | `scan`, `list`, `duplicates`, `compare-revisions` | Read-only corpus indexing and heuristics |
| `firmware` | `import`, `inspect`, `analyze`, `compare`, `patch`, `derivatives`, `restore` | Inspection and safe working copies |
| `architecture` | `identify` | Correlated instruction-set, MCU, and memory-map evidence |
| `ghidra` | `status`, `verify-synthetic`, `verify-m32r`, `analyze` | Headless integration with explicit guardrails |
| `binary` | `entropy`, `strings`, `parse-format` | General binary utilities |
| `report` | `generate` | Markdown, JSON and CSV reports |
| `maps` | `add`, `list`, `show`, `revise`, `reject`, `seed` | Versioned memory-map hypotheses (never verified facts) |
| `simulate` | `describe`, `list`, `run`, `fault`, `validate` | Model-based simulation interface (no firmware execution) |
| `native` | `info`, `run`, `validate` | Experimental native M32R execution (read-only firmware) |
| `functions` | `classify` | Firmware function classification |
| `auxiliary` | `info`, `compare`, `verify`, `statistics`, `regions`, `correlate`, `crypto-scan` | Auxiliary dump analysis |

## Workbench (desktop GUI)

YEFL includes a PySide6 desktop application for navigating firmware analysis results.

```powershell
python -m yefl.workbench
# or
python -m yefl workbench
# optional: specify database path
python -m yefl workbench path\to\yefl.db
```

The current MVP provides a **Function Analysis** view: firmware variant selection, function browsing, address/name search, disassembly listing, callers/callees, memory references, and properties. It uses real repository data (no fake or hardcoded results).

See `research/YEFL_WORKBENCH_ARCHITECTURE.md` for architecture details.

## Tests

```powershell
python -m unittest discover -s tests -v
```

The suite (205 tests) covers binary primitives, format parsers, SQLite persistence, corpus scans, duplicate detection, safe patch/restore, CLI exit codes, Ghidra guards and target forwarding, independent M32R decoding (54 mnemonics), vector classification, body comparison, architecture correlation, native execution, auxiliary memory analysis, crypto analysis, Workbench smoke tests, and Core API integration. Generated artifacts under `data/` and `workspace/` are ignored by Git.

## Repository layout

- `yefl/` — Python package and CLI
- `tests/` — unit and CLI integration tests
- `tools/` — research tools, Ghidra script, downloaded tools (ignored)
- `synthetic_firmware/` — deterministic, documented synthetic fixtures
- `workspace/reports/` — generated JSON/CSV/Markdown reports (ignored)
- `research/` — public research notes and local M32R correlation records
- root markdown files — status, decisions, issues, research index, resource policy

## Research tools

- `tools/m32r_decoder_crosscheck.py` — independent decoder built from Renesas/binutils encodings; compares against stored Ghidra inventories.
- `tools/m32r_body_compare.py` — compares 6D3 and 6BU code bodies outside the shared boot prefix.

## Evidence boundary

File hashes, sizes, byte histograms, and string offsets are observations. Entropy windows, vector-like tables, pointer candidates, memory-map addresses, and reset semantics are heuristics until independently verified. The M32R instruction-set finding for `VX1100.MPC` is `IDENTIFIED` from correlated local evidence; it is not an exact MCU identification and does not authorize emulation. See `research/M32R_REAL_FIRMWARE_CORRELATION.md`, `research/M32R_DECODER_CROSSCHECK.md`, `research/M32R_BODY_COMPARISON.md`, `FIRMWARE_CORPUS_REPORT.md`, `RESEARCH_INDEX.md`, and `KNOWN_ISSUES.md` before drawing conclusions.

## Repository and firmware policy

Original firmware dumps are **not** committed to this repository. They are protected local research inputs. Only derived evidence (hashes, offsets, analysis results) is tracked. See `research/GITHUB_REPOSITORY_AUDIT.md` for the audit of the public repository's firmware exposure and the remediation plan.
