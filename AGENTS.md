# AGENTS.md — YEFL working rules

These rules apply to every human or automated agent working in this repository.

## Protected evidence

- `C:\Users\NFogmann\Documents\DUMPS` is protected, read-only source evidence.
- Never overwrite, rename, move, delete, patch, or reformat any original file there.
- Reading, hashing, and stat-ing originals is permitted.
- Importing firmware means registering a reference path and SHA-256 in SQLite, not copying the dump into the project.

## Excluded files (do not analyze)

- Any file of exactly **81,984 bytes** is a firmware backup image.
- These files are explicitly out of scope. Do not analyze their entropy, compression, encryption, container format, or structure; do not build parsers for them; do not attempt to reconstruct them.
- This rule overrides older research queue entries that listed these images as open questions.
- If a corpus record is needed, register only the path and SHA-256, then stop.

## Hardware and safety

- No physical ECU access, flashing, programming, or hardware-dependent workflow is authorized.
- Do not add code that writes to a serial device, CAN interface, JTAG adapter, or boot loader.
- If a hardware workflow is ever proposed, it must be a separate, explicitly approved project phase.

## Evidence and confidence

- Use exactly these labels: `UNKNOWN`, `POSSIBLE`, `CANDIDATE`, `IDENTIFIED`, `VERIFIED`.
- File size, SHA-256, and byte values are observations.
- Architecture, memory map, vector tables, and calibration locations are hypotheses until independently verified.
- Never claim an exact MCU, reset vector, or memory map from entropy or string heuristics alone.
- Record architecture findings per file and per evidence set. The `VX1100.MPC` instruction set is `IDENTIFIED` as M32R-family big-endian; the exact MCU part, full memory map, and startup semantics remain unverified.

## Emulation and simulation

- Native emulation and model-based simulation are separate workstreams.
- Do not start native emulation before the processor, endianness, memory map, and reset behaviour are verified.
- A model-based simulation must be labelled as a model, not as firmware execution.

## Derivatives and persistence

- The parent SHA-256 must be preserved in every derivative record.
- Patched or restored files go only under `workspace/modified/` unless the user explicitly provides another workspace output path.
- Never point a derivative output at the protected source corpus.
- SQLite state belongs under `data/`; generated reports belong under `workspace/reports/`.

## Research and privacy

- Public research may use public web material only.
- Never upload firmware bytes, extracted strings from firmware, or full hashes to external services.
- Record source URLs, access date, and confidence in `RESEARCH_INDEX.md`.

## Development workflow

1. Prefer CLI commands and small modules with tests.
2. Update documentation in the same change as code or findings.
3. Run `python -m unittest discover -s tests -v` after changes.
4. Regenerate reports with `python -m yefl --json report generate --include-environment`.
5. Do not commit generated databases, reports, downloaded tools, or Ghidra distributions.
6. Ghidra analysis with an explicit processor requires `--acknowledge-unverified`; store results as `UNKNOWN`.

## Definition of done

A task is done when code works, tests pass, reports/docs are refreshed, protected hashes are unchanged, and no claim exceeds its evidence.
