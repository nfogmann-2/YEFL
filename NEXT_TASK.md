# Next Task

## Primary objective

Consolidate the M32R instruction-set finding into a defensible, reproducible evidence base, then reduce the memory-map and startup hypotheses without overstating them. Native emulation stays blocked.

## Immediate actions

1. **Cross-check the decoder**
   - Re-check the ten most frequent decoded instructions in `VX1100.MPC` against the Renesas/Mitsubishi manuals.
   - Use a second independent decoder or a hand-assembled fixture for `LDI`, `MVTC`, `LD24`, `ST`, `STB`, `BL`, and `PUSH`/`POP`.
   - Record any disagreement in `KNOWN_ISSUES.md`; do not promote confidence silently.

2. **Extend the correlation to `Sport.MPC`**
   - Run the guarded M32R experiment on `FW-5675CD818B25` with explicit and vector-derived targets.
   - Compare vector density, reset target, function prologues, and observed high addresses with `VX1100.MPC`.
   - Treat shared structure as family-level evidence only; do not assume a shared exact MCU map.

3. **Map hypotheses, not facts**
   - Add a `maps` command group that stores versioned memory-map hypotheses with evidence and confidence.
   - Keep `0x3FFFA` as an aftermarket calibration-number candidate only; never reinterpret it as a reset vector.
   - Label `0x800004`, `0x807F54`, `0x807FF4`, `0x807FF8`, and `0x808000` as observed operands until a device document or PCB confirms their roles.

4. **Investigate the 81,984-byte images**
   - Test for container headers, compression, encryption, or checksummed blocks without treating entropy alone as proof.
   - Keep them separate from the 512 KiB memory-map work.

5. **Plan model-based simulation**
   - Define a simulation interface that consumes named signals and calibration tables, not raw firmware execution.
   - Keep it separate from native emulation and document the boundary.

## Do not do yet

- Do not start a native emulator.
- Do not flash or connect to hardware.
- Do not claim an exact MCU part number.
- Do not treat the third-party SLEIGH module's peripheral symbols as 6D3 facts.
- Do not modify anything in `C:\Users\NFogmann\Documents\DUMPS`.

## Exit criteria for this task

The M32R instruction-set finding has a second-source cross-check or a documented caveat, `Sport.MPC` has a comparable correlation record, and memory-map claims are stored as labelled hypotheses. Native emulation remains disabled until an exact device map, peripheral model, and reset behaviour are verified.
