# Known Issues

## Evidence limitations

1. **Architecture is unverified.** Overall confidence is `UNKNOWN`; M32R-family is `CANDIDATE` only.
2. **No exact MCU part number.** Public sources identify Mitsubishi/Melco context but not a specific chip on a 6D3 PCB.
3. **No full memory map.** `0x3FFFA` is a public aftermarket calibration-number candidate for some 512 KB Mitsubishi Yamaha definitions, not a proven vector.
4. **High-entropy images are opaque.** The 81,984-byte `VX1100`/`VX1100_2` files resist string and vector heuristics; a container, encryption, or compression layer remains possible.
5. **Vector heuristics are assumption-bound.** Plausible ranges use unproven base addresses of `0x00000000`, `0x01000000`, and `0xFF000000`.
6. **Pointer candidates are assumption-bound.** They depend on unproven base addresses and alignment.

## Tooling limitations

7. **Ghidra has no core M32R module in 12.1.4.** Community SLEIGH support exists publicly but is not yet validated or integrated.
8. **Ghidra results remain `UNKNOWN`.** `ghidra analyze` requires explicit acknowledgement of an unverified processor.
9. **Java output discovery needed a fix.** Environment reports now combine stdout and stderr so Java 21 is detected correctly.
10. **Git PATH may be stale.** Git 2.56.1 is installed, but a fresh shell may be needed before `git` resolves; full path is `C:\Program Files\Git\cmd\git.exe`.
11. **No .NET SDK, `gcc`, or `cl`.** Current work remains Python/Ghidra based.
12. **No GUI or debugger yet.** CLI and reports are the supported interface.
13. **No native emulator or model-based simulation yet.** Both are intentionally unimplemented.

## Repository limitations

14. `data/` and `workspace/` are ignored by Git; reports and databases must be regenerated when cloning.
15. `tools/downloads/` and `tools/ghidra/` are ignored; Ghidra must be re-downloaded or placed there for Ghidra commands.
16. The S-record and Intel HEX parsers are strict; unsupported record types fail with `FormatError`.

## Resolution status

Items 1–6 require additional evidence, preferably PCB/label documentation or verified processor-module correlation. Items 7–13 are environment/planning limitations and are addressed in `NEXT_TASK.md`. Items 14–16 are intentional design choices.
