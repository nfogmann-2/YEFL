# Public Evidence Notes — Yamaha 6D3 ECU Family

Access date: 2026-12-01. Public sources only. No firmware bytes were submitted to external services.

## Scope

This file records public evidence about the Yamaha `6D3-8591A-*` ECU family. It is deliberately separated from local firmware analysis so that indirect catalogue/tool evidence is not confused with verified ECU internals.

## Vehicle and engine fitment

### Finding

`6D3-8591A-*` ECUs are fitted to Yamaha VX / VX1100 WaveRunner personal watercraft, mainly model years 2005–2009. Public listings include:

- `6D3-8591A-00`
- `6D3-8591A-A0`
- `6D3-8591A-10`
- `6D3-8591A-12`
- `6D3-8591A-21`
- `6D3-8591A-B0`
- `6D3-8591A-B1`
- `6D3-8591A-B2`
- `6D3-8591A-C0`
- `6D3-8591A-C1`

### Confidence

- Fitment family: `IDENTIFIED`
- 998 cm³ / four-cylinder detail: `POSSIBLE` (aftermarket tool list, not manufacturer specification sheet)

### Caveats

These are ECU assembly part numbers. They are not MCU part numbers and do not prove which processor is inside the case.

## ECU supplier and CPU family

### Finding

Aftermarket tool vendors describe relevant applications as Mitsubishi / Melco ECUs:

- Alientech lists `ECM Mitsubishi` and `Direct Jtag(Mitsubishi) 574`.
- Dimsport lists Mitsubishi/Melco Yamaha groups involving `MH7xxx/MH8xxxx`, with examples such as `MH7203` and `MH8102F`.
- MMS-Flasher and other tools group Mitsubishi ECUs under M32R and list parts such as `MH8102F`, `MH8201F`, `MH8202F`, and `MH8301F`–`MH8305F`.

### Confidence

- Mitsubishi/Melco ECU context: `CANDIDATE`
- M32R / MH7xxx / MH8xxx family plausibility: `CANDIDATE`
- Exact 6D3 MCU: `UNKNOWN`

### Caveats

- Alientech `574` is a vendor protocol/group identifier.
- Dimsport plugin `574` is a different vendor's plugin ID.
- These identifiers must not be treated as equivalent or as proof of `MH7203`.
- No public source found ties a specific `F8T*` or `MH*` marking to a 6D3 PCB.

## Memory and calibration clues

### Finding

Aftermarket XDF listings identify `6D3-8591A-10`, `-12`, and `-B0` under Mitsubishi 512 KB Yamaha Jet Ski definitions. A separate aftermarket identification page places Mitsubishi 512 KB Yamaha calibration numbers at `0x3FFFA`.

### Confidence

- 512 KB for listed definitions: `CANDIDATE`
- `0x3FFFA` calibration-number location: `POSSIBLE`
- Full memory map: `UNKNOWN`
- Boot/reset vector: `UNKNOWN`

### Caveats

- `0x3FFFA` is a calibration ID address, not evidence of a boot vector.
- These listings do not prove the flash size or layout of every 6D3 variant.

## Architecture documentation

### Finding

Renesas/Mitsubishi M32R documentation describes a 32-bit RISC architecture with 16 32-bit general registers, `R14` as link register, `R15` as stack pointer, and a 64-bit accumulator. This is useful reference material only if the exact MCU family is later verified.

Ghidra 12.1.4 core modules include M16C, SuperH, SuperH4, and V850. They do not include M32R, H8S, or RH850. Community M32R SLEIGH support exists but is not validated here.

### Confidence

- M32R architecture facts: `VERIFIED` (for M32R generally)
- Ghidra module inventory in bundled 12.1.4: `VERIFIED`
- Relevance to 6D3: `UNKNOWN`

## Unresolved gaps

- Exact MCU part number in any 6D3 ECU.
- PCB board number and component markings.
- Whether all 6D3 variants share the same MCU and memory size.
- Full flash and RAM map.
- Reset/boot vector address.
- Bootloader and recovery procedure.
- Public 6D3 reverse-engineering or emulation project.
- Manufacturer confirmation of ECU supplier.

## Most decisive next evidence

A clear PCB/label photograph showing the `F8T*`, `MH*`, flash device, and Yamaha board markings would resolve more uncertainty than additional public catalogue searches.
