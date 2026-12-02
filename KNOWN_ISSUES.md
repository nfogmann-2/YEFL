# Known Issues

## Evidence limitations

1. **Instruction-set confidence is file-specific.** `VX1100.MPC` is `IDENTIFIED` as M32R-family big-endian from correlated local evidence. `Sport.MPC` has not yet been through the same correlation, and the 81,984-byte images remain `UNKNOWN`.
2. **No exact MCU part number.** Public sources identify Mitsubishi/Melco context but not a specific chip on a 6D3 PCB. `architecture identify` therefore keeps `mcu: null`.
3. **No verified full memory map.** Observed operands such as `0x800004`, `0x807F54`, `0x807FF4`, `0x807FF8`, and `0x808000` are labelled `CANDIDATE`. SFR/RAM assignment comes from the module's generic M32R context, not a 6D3 map.
4. **Reset/startup semantics are not hardware-traced.** `0x0 -> BRA 0x200` and the init sequence are coherent disassembly, not verified reset behaviour.
5. **`0x3FFFA` remains a candidate.** It is a public aftermarket calibration-number candidate for some 512 KB Mitsubishi Yamaha definitions, not a proven vector.
6. **High-entropy images are opaque.** The 81,984-byte `VX1100`/`VX1100_2` files resist string and vector heuristics; a container, encryption, or compression layer remains possible.
7. **Vector heuristics are assumption-bound.** Plausible BRA targets are accepted only when they fall inside the image; this depends on the chosen load base of `0x00000000`.
8. **Pointer candidates are assumption-bound.** They depend on the image size and alignment used by the classifier.
9. **The third-party SLEIGH module is only partially validated.** Synthetic verification covers `NOP`, `ADD`, `ADDI`, `LD24`, and `JMP`. Other instructions, including the parallel/alignment `NOP` form, should be cross-checked against a second decoder.
10. **The random control is not a cross-architecture control.** It shows that random bytes do not reproduce the observed structure under this module; disassembling the same image as another 32-bit big-endian family remains useful future work.

## Tooling limitations

11. **Ghidra has no core M32R module in 12.1.4.** Support comes from the isolated third-party `ripnet/ghidra-m32r` module, which is Git-ignored and must be re-provisioned from `research/M32R_SLEIGH_PROVENANCE.md`.
12. **Raw Ghidra results remain `UNKNOWN`.** `ghidra analyze` requires explicit acknowledgement of an unverified processor. The stored `ghidra_inventory` keeps `confidence: UNKNOWN`; architecture confidence is computed separately.
13. **Instruction export is capped at 20,000 entries.** The sample does not cover the whole image.
14. **Java output discovery needed a fix.** Environment reports now combine stdout and stderr so Java 21 is detected correctly.
15. **Git PATH may be stale.** Git 2.56.1 is installed, but a fresh shell may be needed before `git` resolves; full path is `C:\Program Files\Git\cmd\git.exe`.
16. **No .NET SDK, `gcc`, or `cl`.** Current work remains Python/Ghidra based.
17. **No GUI or debugger yet.** CLI and reports are the supported interface.
18. **No native emulator or model-based simulation yet.** Both are intentionally unimplemented.

## Repository limitations

19. `data/` and `workspace/` are ignored by Git; reports and databases must be regenerated when cloning.
20. `tools/downloads/`, `tools/ghidra/`, and `tools/experiments/` are ignored; Ghidra and the M32R module must be re-provisioned for Ghidra commands.
21. The S-record and Intel HEX parsers are strict; unsupported record types fail with `FormatError`.

## Resolution status

Items 1–10 require additional evidence: a second decoder cross-check, `Sport.MPC` correlation, device/PCB documentation, or hardware tracing. Items 11–18 are tooling or planning limitations and are tracked in `NEXT_TASK.md`. Items 19–21 are intentional design choices.
