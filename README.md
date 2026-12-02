# Yamaha ECU Firmware Lab (YEFL)

YEFL is a Windows-compatible, CLI-first laboratory for evidence-based analysis of the Yamaha 6D3 firmware family. It is currently a static-analysis and cataloguing project. It does **not** flash, program, emulate, or communicate with an ECU.

## Current state (2026-12-02)

- Python 3.15 implementation; no third-party runtime dependencies for the core CLI.
- 5 protected source dumps catalogued by reference as 4 unique SHA-256 hashes plus 1 exact duplicate pair.
- Intel HEX and Motorola S-record parsers, raw binary inspection, entropy/strings/vector heuristics, SQLite persistence, reports, and safe derivative handling are implemented.
- Ghidra 12.1.4 is bundled under `tools/ghidra/`. The headless pipeline and an isolated community M32R module are validated on synthetic fixtures.
- Correlated local analysis identifies `VX1100.MPC` as M32R-family big-endian code: documented `BRA` table, reset `0x0 -> BRA 0x200`, coherent startup sequence, and repeated function prologues. The exact MCU and full memory map remain unverified.
- A deterministic 512 KiB random control does not reproduce the M32R structure under the same module and settings.
- Git 2.56.1 is installed at `C:\Program Files\Git\cmd\git.exe` (may require a fresh shell before `git` is on `PATH`).
- **Native emulation has not been started.** It remains blocked until the memory map, peripherals, and reset behaviour are verified.

## Safety model

1. `C:\Users\NFogmann\Documents\DUMPS` is immutable evidence. YEFL only reads and hashes it.
2. Imports catalogue a reference path; they do not copy firmware into the project.
3. Modified firmware is written only under `workspace/modified/` and is recorded with its parent SHA-256 and patch history.
4. Public research uses public material only; firmware bytes are never uploaded.
5. Findings use the confidence labels `UNKNOWN`, `POSSIBLE`, `CANDIDATE`, `IDENTIFIED`, and `VERIFIED`.

## Quick start

Run from `C:\Users\NFogmann\Documents\YEFL`:

```powershell
python -m yefl --json environment inspect --write
python -m yefl --json corpus scan --root 'C:\Users\NFogmann\Documents\DUMPS' --write-report
python -m yefl --json corpus list
python -m yefl --json firmware analyze FW-F1ABD4C9AC6B
python -m yefl --json architecture identify FW-F1ABD4C9AC6B
python -m yefl --json report generate --include-environment
python -m yefl --json project status
```

Ghidra commands:

```powershell
python -m yefl --json ghidra status
python -m yefl --json ghidra verify-synthetic
python -m yefl --json ghidra verify-m32r
python -m yefl --json ghidra analyze FW-F1ABD4C9AC6B --processor m32r:2:default --use-vector-targets --acknowledge-unverified
python -m yefl --json architecture identify FW-F1ABD4C9AC6B
```

`ghidra analyze` refuses an explicit processor unless `--acknowledge-unverified` is supplied. Even then the stored inventory is `UNKNOWN` because the processor choice is user-supplied. Architecture confidence is computed separately from vector structure, reset coherence, and function-prologue correlation. `--target` may be repeated to force explicit addresses; `--use-vector-targets` adds plausible in-image vector targets.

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
| `project` | `status` | Current database/project summary |

## Tests

```powershell
python -m unittest discover -s tests -v
```

The suite covers binary primitives, format parsers, SQLite persistence, corpus scans, duplicate detection, safe patch/restore, CLI exit codes, Ghidra guards and target forwarding, independent M32R decoding, vector classification, and architecture correlation. Generated artifacts under `data/` and `workspace/` are ignored by Git.

## Repository layout

- `yefl/` — Python package and CLI
- `tests/` — unit and CLI integration tests
- `tools/` — exploratory inspector, Ghidra script, downloaded tools (ignored)
- `synthetic_firmware/` — deterministic, documented synthetic fixtures
- `workspace/reports/` — generated JSON/CSV/Markdown reports
- `research/` — public research notes and local M32R correlation records
- root markdown files — status, decisions, issues, research index, resource policy

## Evidence boundary

File hashes, sizes, byte histograms, and string offsets are observations. Entropy windows, vector-like tables, pointer candidates, memory-map addresses, and reset semantics are heuristics until independently verified. The M32R instruction-set finding for `VX1100.MPC` is `IDENTIFIED` from correlated local evidence; it is not an exact MCU identification and does not authorize emulation. See `research/M32R_REAL_FIRMWARE_CORRELATION.md`, `FIRMWARE_CORPUS_REPORT.md`, `RESEARCH_INDEX.md`, and `KNOWN_ISSUES.md` before drawing conclusions.
