# Next Task

## Primary objective

Reduce the architecture hypothesis from `CANDIDATE` to `IDENTIFIED` or `VERIFIED`, or explicitly reject it.

## Immediate actions

1. **Validate M32R tooling**
   - Inspect the community `ripnet/ghidra-m32r` SLEIGH module in an isolated directory.
   - Do not install it into the bundled Ghidra distribution until its provenance and compatibility with Ghidra 12.1.4 are recorded.
   - Create a synthetic M32R instruction fixture and verify disassembly before touching real firmware.

2. **Run an explicitly labelled Ghidra experiment**
   - Only after step 1 succeeds, run:
     `python -m yefl --json ghidra analyze FW-F1ABD4C9AC6B --processor M32R:BE:32:default --acknowledge-unverified`
   - Treat any output as `UNKNOWN` unless vector targets align with plausible instruction boundaries and this is recorded as independent evidence.

3. **Map analysis priorities**
   - Inspect offsets around `0x3FFFA` in the 524,288-byte images as a calibration-number candidate only, per public aftermarket evidence.
   - Do not reinterpret it as a boot/reset vector.
   - Add a `maps` command group for versioned memory-map hypotheses once evidence exists.

4. **Plan model-based simulation**
   - Define a simulation interface that consumes named signals and calibration tables, not raw firmware execution.
   - Keep it separate from native emulation.

## Do not do yet

- Do not start a native emulator.
- Do not flash or connect to hardware.
- Do not claim an exact MCU part number.
- Do not modify anything in `C:\Users\NFogmann\Documents\DUMPS`.

## Exit criteria for this task

`architecture identify` has either a verified processor entry or a documented rejection of the M32R-family hypothesis with alternative candidates. Native emulation remains disabled until that condition is met.
