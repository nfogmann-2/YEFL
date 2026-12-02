# Firmware Identifier Strings (6D3 / 6BU corpus)

**Date:** 2026-12-02  
**Method:** offline byte inspection of the protected corpus; no file was modified.  
**Scope:** the two 524,288-byte images. The 81,984-byte images contain no comparable ASCII identifier.

## Observations (VERIFIED byte values)

| File | Offset | Bytes (hex) | ASCII | SHA-256 |
| --- | ---: | --- | --- | --- |
| `Sport.MPC` | `0x3FF5E` | `10 03` | — | `5675cd818b258300e1759bf1fc6db008bea6b342c7d9e85330051062463a70dc` |
| `Sport.MPC` | `0x3FF60` | `10 00 ED FF` | — | same |
| `Sport.MPC` | `0x3FF64` | `36 42 55 38 35 39 31 41 30 30` | `6BU8591A00` | same |
| `Sport.MPC` | `0x3FFFA` | `48 41 44 31 38 37` | `HAD187` | same |
| `VX1100.MPC` | `0x3FF5E` | `10 03` | — | `f1abd4c9ac6bbe2904f40cc0875aa76f662cab4cd8fd21944c85234cbe6d0929` |
| `VX1100.MPC` | `0x3FF60` | `10 00 ED FF` | — | same |
| `VX1100.MPC` | `0x3FF64` | `36 44 33 38 35 39 31 41 42 30` | `6D38591AB0` | same |
| `VX1100.MPC` | `0x3FFFA` | `48 41 44 31 32 34` | `HAD124` | same |

Additional shared bytes in both images: `0x3FFC9..0x3FFCB` = `40 00 01`; the word at `0x3FFC0` differs (`9E1FA8E8` vs `DBB4F841`).

## Interpretation

1. `0x3FF64` holds a ten-character ASCII string in Yamaha ECU part-number format. **IDENTIFIED**: the literal strings decode to `6BU-8591A-00` and `6D3-8591A-B0`.
2. Public Yamaha parts listings confirm both numbers are VX1100 WaveRunner ECU assemblies, from different model-year ranges. **IDENTIFIED**. This makes the corpus a two-part-number VX1100 set, not a single 6D3 revision series.
3. `0x3FFFA` (last six bytes of the file) holds an ASCII code (`HAD187`, `HAD124`). **IDENTIFIED** as an ASCII identifier field. Its exact meaning (calibration code, software level, or build tag) is **CANDIDATE**.
4. The earlier public claim that `0x3FFFA` is a calibration-number address is consistent with these bytes, but the field still must not be treated as a vector or as proof of calibration semantics.
5. These strings are evidence about the *image label*, not proof that an image is stock or unmodified.

## Public sources

| Source | URL | Used for | Confidence / caveat |
| --- | --- | --- | --- |
| PartsPak `6BU-8591A-00-00` | https://www.partspak.com/yamaha/products/6bu-8591a-00-00-engine-control-unit | 6BU is a Yamaha VX1100 ECU assembly (2010–2011 fitment) | Medium-high; aftermarket seller of OEM parts |
| Yamaha Online Parts `6BU-8591A-A0-00` | https://yamahaonlineparts.com/products/yamaha-6bu-8591a-a0-00-engine-control-unit-assembly | 6BU ECU family exists | Medium-high; seller page |
| PartsVu `6D3-8591A-00-00` | https://partsvu.com/products/yamaha-engine-control-unit-assy-6d3-8591a-00-00 | 6D3 is a VX1100 / VX Sport ECU assembly | Medium-high; seller page |
| Yamaha Online Parts `6D3-8591A-00-00` | https://yamahaonlineparts.com/products/yamaha-6d3-8591a-00-00-engine-control-unit-assembly | 6D3 ECU family exists | Medium-high; seller page |

Access date: 2026-12-02. Public material only; no firmware bytes or strings were uploaded.

## Effect on the project

- Treat `Sport.MPC` as a **6BU-8591A-00** image, not as a 6D3-8591A image. Do not assume a shared memory map or peripheral set with `VX1100.MPC`.
- The M32R finding for `VX1100.MPC` must not be copied to `Sport.MPC` without its own correlation pass.
- `FIRMWARE_CORPUS_REPORT.md` should carry the part number as metadata in a future schema/report change.

## Open questions

- Do `HAD124`/`HAD187` correspond to known Yamaha calibration/software codes?
- Is `0x3FF5E..0x3FFFF` a fixed identification block across other 6D3/6BU images?
- Does a 6BU image share the reset vector layout at `0x0`/`0x90` with the 6D3 image?
