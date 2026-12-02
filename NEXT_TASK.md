# Next Task

**Updated:** 2026-12-02 (SESSION-20261202-001)

## Primary objective

Finish Phase 1 evidence work: give `Sport.MPC` its own guarded M32R correlation, cross-check the third-party decoder, and keep memory-map claims as labelled hypotheses. Native emulation stays blocked.

## Corpus identity (new, verified)

| File | Embedded identifier | Public match | Consequence |
| --- | --- | --- | --- |
| `VX1100.MPC` / `VX1100_burnt` | `6D38591AB0` @ `0x3FF64` | `6D3-8591A-B0` | Earlier VX1100 ECU |
| `Sport.MPC` | `6BU8591A00` @ `0x3FF64` | `6BU-8591A-00` | Later VX1100 ECU; different part number, so do **not** inherit the 6D3 memory map or architecture result |

## Immediate actions

1. **Correlate `Sport.MPC` (next)**
   - Run `ghidra analyze` on `FW-5675CD818B25` with explicit and vector-derived targets, keeping raw output `UNKNOWN`.
   - Compare vector density, reset target, function prologues, and high operands with `FW-F1ABD4C9AC6B`.
   - Treat shared structure as family-level evidence only; a different part number does not imply an identical memory map.
   - Record the result in `research/` and update `PROJECT_STATUS.md` / `KNOWN_ISSUES.md`.

2. **Cross-check the decoder**
   - Re-check the ten most frequent decoded instructions against the Renesas/Mitsubishi manuals.
   - Use a second independent decoder or hand-assembled fixtures for `LDI`, `MVTC`, `LD24`, `ST`, `STB`, `BL`, and `PUSH`/`POP`.
   - Record disagreements in `KNOWN_ISSUES.md`; do not promote confidence silently.

3. **Map hypotheses, not facts**
   - Add a `maps` command group that stores versioned memory-map hypotheses with evidence and confidence.
   - Keep `0x3FFFA` as an ASCII identifier field with `CANDIDATE` semantics; never reinterpret it as a reset vector.
   - Label `0x800004`, `0x807F54`, `0x807FF4`, `0x807FF8`, and `0x808000` as observed operands until a device document or PCB confirms their roles.

4. **Investigate the 81,984-byte images**
   - The pair differs in 80,927 of 81,984 bytes but shares the final 489 bytes (from `0x13E57`).
   - Test container, compression, encryption, and shared-trailer hypotheses without treating entropy alone as proof.
   - Keep them separate from the 512 KiB memory-map work.

5. **Plan model-based simulation**
   - Define a simulation interface that consumes named signals and calibration tables, not raw firmware execution.
   - Keep it separate from native emulation and document the boundary.

## Do not do yet

- Do not start a native emulator.
- Do not flash, connect to hardware, or upload firmware data.
- Do not claim an exact MCU part number.
- Do not treat the third-party SLEIGH module's peripheral symbols as 6D3 or 6BU facts.
- Do not modify anything in `C:\Users\NFogmann\Documents\DUMPS`.

## Exit criteria for this task

`Sport.MPC` has a comparable correlation record that respects its separate part number, the M32R instruction-set finding has a second-source cross-check or a documented caveat, and memory-map claims are stored as labelled hypotheses. Native emulation remains disabled until an exact device map, peripheral model, and reset behaviour are verified.
