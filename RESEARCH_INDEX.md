# Research Index

Public research only. No firmware bytes, firmware strings, or full dumps were uploaded to any external service. Access date for all sources: 2026-12-01.

## Evidence summary

| Claim | Confidence | Basis |
| --- | --- | --- |
| 6D3-8591A variants fit Yamaha VX/VX1100 WaveRunner models, mainly 2005–2009 | IDENTIFIED | Yamaha parts catalogues and OEM parts listings |
| Relevant engine is commonly listed as 998 cm³, four-cylinder petrol | POSSIBLE | Aftermarket tool application list, not a manufacturer specification sheet |
| ECU is described as Mitsubishi/Melco in aftermarket tooling | CANDIDATE | Alientech and Dimsport application lists |
| M32R / MH7xxx / MH8xxx family is plausible for Mitsubishi ECUs | CANDIDATE | Aftermarket CPU-group listings and Renesas M32R documentation; not tied to a specific 6D3 PCB |
| Exact 6D3 MCU part number is unknown | UNKNOWN | No public teardown, board marking, or manufacturer document found |
| Some `6D3-8591A-10/-12/-B0` definitions are marketed as Mitsubishi 512 KB Yamaha | CANDIDATE | Aftermarket XDF seller listings |
| `0x3FFFA` is a calibration-number address for Mitsubishi 512 KB Yamaha definitions | POSSIBLE | Aftermarket identification page; not a boot vector |
| Core Ghidra 12.1.4 includes V850, SuperH, SuperH4, M16C but no M32R | VERIFIED | Bundled Ghidra processor directory check |
| Community M32R SLEIGH support exists | POSSIBLE | Public GitHub repository; not validated here |

## Source register

| Source | URL | Used for | Confidence / caveat |
| --- | --- | --- | --- |
| Yamaha VX1100 parts catalogue (2005) | http://yamaparts.com.br/dbimg/pdf/180_954.pdf | `6D3-8591A-A0`, `6D3-8591A-00`, model fitment | High for fitment; manufacturer-derived PDF hosted by third party |
| Yamaha VX1100-F parts catalogue | https://manualmachine.com/yamaha/vx1100f/9258126-parts-catalogue-07 | `-00`, `-10`, model years | Medium-high; third-party hosted |
| Yamaha VX1100B-F/VX1100A-F parts catalogue | https://manualmachine.com/yamaha/vx1100bf/9258119-parts-catalogue-07 | `-A0`, `-B0`, model years | Medium-high; fitment only |
| Yamaha VX1100A-G/VX1100B-G parts catalogue | https://manualmachine.com/yamaha/vx1100bg/9258131-parts-catalogue-08 | `-B0`, `-C0`, model years | Medium-high; fitment only |
| Yamaha Online Parts `-00-00` | https://yamahaonlineparts.com/products/yamaha-6d3-8591a-00-00-engine-control-unit-assembly | Fitment for `-00` | Medium-high; seller page |
| Yamaha Online Parts `-C1-00` | https://yamahaonlineparts.com/products/yamaha-6d3-8591a-c1-00-engine-control-unit-assembly | Fitment for `-C1` | Medium-high; seller page |
| Alientech KSuite 3.19 application list | https://carfile.org/kessktag/kessktag.pdf | `ECM Mitsubishi`, `998`, `Direct Jtag(Mitsubishi) 574`, 6D3 variants | Medium; `574` is vendor-specific, not an MCU part |
| Dimsport New Trasdata application list | https://www.turboperformance.shop/media/pdf/a8/0f/6f/NewTrasdata-ECUapplicationlist-relA-15.pdf | MH7xxx/MH8xxx, `MH7203`, `MH8102F` context | Medium; not tied to 6D3 specifically |
| MMS-Flasher documentation | https://ms-group.pl/wp-content/uploads/2023/07/MMS-Flasher.pdf | Mitsubishi M32R CPU context | Medium; family context only |
| OldSkullTuning Mitsubishi 512 KB Yamaha Jet Ski | https://oldskulltuning.shop/collections/mitsubishi-512kb-yamaha-jet-ski | `-10`, `-12`, `-B0` XDF listings | Medium; aftermarket seller |
| OldSkullTuning calibration identification | https://oldskulltuning.shop/pages/calibration-numbers-identification | `0x3FFFA` calibration-number claim | Medium/possible; not a vector |
| Renesas M32R Family Software Manual | https://www.renesas.com/en/document/mas/m32r-family-software-manual | M32R register architecture | High for M32R, not for 6D3 identity |
| Ghidra processors | https://github.com/NationalSecurityAgency/ghidra/tree/master/Ghidra/Processors | Core processor module check | High, verified locally against 12.1.4 |
| ripnet/ghidra-m32r | https://github.com/ripnet/ghidra-m32r | Community M32R SLEIGH existence | Medium; unvalidated |

## Interpretation rules

- A source that describes a *family* cannot identify an exact chip inside a 6D3 ECU.
- Vendor plugin numbers are not portable across tools; Alientech `574` and Dimsport `574` are different systems.
- A calibration-number address is not a reset vector or boot vector.
- Aftermarket listings are useful clues, not manufacturer confirmation.

Detailed notes are in `research/PUBLIC_EVIDENCE.md`.
