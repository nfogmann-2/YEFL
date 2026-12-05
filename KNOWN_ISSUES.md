# Known Issues

## Evidence limitations

1. **Instruction-set confidence is file-specific but correlated for both 512 KiB images.** `VX1100.MPC` and `Sport.MPC` each have their own Ghidra inventory and both reach `IDENTIFIED` as M32R-family big-endian. The two images are byte-identical through `0x22D`; the differing 6BU bodies were separately compared and are `IDENTIFIED` as M32R (complete `PUSH`/`RET` functions, 816/816 `BL` targets on entries, instruction-mix cosine 0.9998). The 81,984-byte images remain `UNKNOWN`.
2. **No exact MCU part number.** Public sources identify Mitsubishi/Melco context but not a specific chip on a 6D3 PCB. `architecture identify` therefore keeps `mcu: null`.
3. **No verified full memory map.** Observed operands such as `0x800004`, `0x807F54`, `0x807FF4`, `0x807FF8`, and `0x808000` are labelled `CANDIDATE`. SFR/RAM assignment comes from the module's generic M32R context, not a 6D3 map.
4. **Reset/startup semantics are not hardware-traced.** `0x0 -> BRA 0x200` and the init sequence are coherent disassembly, not verified reset behaviour.
5. **`0x3FFFA` is an identifier field with unproven semantics.** Local bytes are ASCII `HAD124` (`VX1100.MPC`) and `HAD187` (`Sport.MPC`). The location is `IDENTIFIED` as a string field, but whether it is a calibration code, software level, or build tag remains `CANDIDATE`. It is not a vector.
6. **High-entropy images are opaque.** The 81,984-byte `VX1100`/`VX1100_2` files resist string and vector heuristics; a container, encryption, or compression layer remains possible.
7. **Vector heuristics are assumption-bound.** Plausible BRA targets are accepted only when they fall inside the image; this depends on the chosen load base of `0x00000000`.
8. **Pointer candidates are assumption-bound.** They depend on the image size and alignment used by the classifier.
9. **The third-party SLEIGH module is cross-checked for a documented subset, not the whole ISA.** Synthetic verification covers `NOP`, `ADD`, `ADDI`, `LD24`, and `JMP`. A separate decoder built from Renesas/binutils encodings agrees on 39,347 instructions across all 54 sampled mnemonics in both images (0 disagreements), including the parallel/alignment `NOP` form and the branch/ALU/memory families. The remaining 1.6% of sampled rows (653 rows, variant forms) and all instruction-boundary decisions are not covered. See `research/M32R_DECODER_CROSSCHECK.md`.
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

Scope note: any file of exactly 81,984 bytes is a firmware backup and is
**excluded** from analysis. Do not investigate its entropy, compression,
encryption, container format, or reconstruction. This is a user decision and
overrides older queue entries.

## YDS reverse-engineering limitations

29. **YDS DB field semantics are partly `IDENTIFIED`, partly `UNKNOWN`.** The
    80-byte header and the fixed-record container are `VERIFIED` for 37/40
    shipped files, and text records decode cleanly. The `Sys` cross-references
    `f4`→`SEItem`, `f8`→`SEForm`, `f9`→`SEUnit`, `f24..f31`→`SEBit`, and the
    polymorphic `f7` (`SEConv`/`SEAct`/`SEBit`) are `IDENTIFIED` by whole-corpus
    referential integrity. Still `CANDIDATE`/`UNKNOWN`: `f5` selector,
    `f36`/`f37` raw range, the `f2`/`f3`/`f6`/`f35` flags, `SEAct` link
    meaning, UI scaling, and the physical ECU channel mapping.
30. **Three DB files do not follow the fixed-record container.** `SEByte.dbf`,
    `SEMap.dbf`, and `SEPat.dbf` are reported as non-conforming. `SEMap.dbf`
    contains little-endian float32 tables; their semantics are `UNKNOWN`.
31. **The earlier DB format note was wrong and is superseded.** The
    "82-byte primary + 8-byte secondary + N×12 entries" model is `REJECTED` as
    a file-container description. See
    `research/yds/YDS_DB_CONTAINER_FORMAT.md` §7.
32. **YDS device and ECU protocol remain hardware-dependent.** `\\.\YDISDevice0`
    IOCTLs, the ECU wire protocol, and physical channel mappings cannot be
    confirmed without hardware access, which is not authorized.
33. **Raw YDS artifacts are local-only.** Decompiled code, traces,
    `FUNCTION_DATABASE.sqlite`, and reconstructed DB bytes are Git-ignored and
    are not part of a clean clone; regenerate them from the installed
    application when needed.

## Repository limitations

19. `data/` and `workspace/` are ignored by Git; reports and databases must be regenerated when cloning.
20. `tools/downloads/`, `tools/ghidra/`, and `tools/experiments/` are ignored; Ghidra and the M32R module must be re-provisioned for Ghidra commands.
21. The S-record and Intel HEX parsers are strict; unsupported record types fail with `FormatError`.

## Recovery additions (2026-12-02)

22. **The corpus spans two part numbers.** `VX1100.MPC` embeds `6D3-8591A-B0`; `Sport.MPC` embeds `6BU-8591A-00`. Both are VX1100 ECU assemblies in public catalogues, but they are different parts and may differ in code, calibration, and memory layout.
23. **`0x3FF64` identity strings are image labels, not integrity proof.** They show which part an image claims to be; they do not prove the image is stock or unmodified.
24. **A prior Ghidra 12.2 download was invalid.** The 107,769,856-byte archive was truncated; it is quarantined as `*.zip.partial`. Current public Ghidra has no core M32R module, so 12.1.4 remains the working tool.
25. **Service-manual ambiguities preserved.** The integrated VX service-manual research (see `reference/manuals/processed/PRIMARY_MODEL_HANDOFF.md` §7) documents unresolved items: APS ECM pairing conflict (2010), ECM L1 color differences (2005 vs 2010), pickup-resistance measurement-point ambiguity, partially decoded symbol-font glyphs, un-extracted 2005 Trouble Analysis Chart dots, untraced joint couplers 1–3, and unknown 2005 steering-sensor lead colors. These remain `UNKNOWN`; do not infer.

## Resolution status

Items 1–10 require additional evidence: broader decoder coverage, device/PCB
documentation, or hardware tracing. The decoder cross-check (item 9) is
`VERIFIED` for the checked subset (39,347 rows, 98.4%), the `Sport.MPC`
correlation is complete, and the differing 6BU bodies are `IDENTIFIED` as M32R.
Items 11–18 are tooling or planning limitations and are tracked in
`NEXT_TASK.md`. Items 19–21 are intentional design choices. Items 29–33 cover
YDS and remain open until loader/UI evidence or authorized hardware tracing is
available.
