# YDS Database Record Semantics (Phase 27)

**Date:** 2026-12-05
**Status:** field cross-references `IDENTIFIED`; several value meanings
`CANDIDATE`; loader-level confirmation and ECU hardware mapping still open.

This document extends `YDS_DB_CONTAINER_FORMAT.md`. It records how the 64-byte
`Sys` records and the `Comm` tables reference each other. It is derived only
from the shipped database files; no hardware was accessed.

## 1. Method

- Read all 28 `DB\Sys\*.dbf` files: **2,334 records**, all 64 bytes, same
  37-field descriptor table.
- Read the text-bearing `Comm` tables (`SEItem`, `SEUnit`, `SEForm`, `SEConv`,
  `SESwitch`, `SEMess`) and the structured tables (`SEBit`, `SEAct`).
- For each `Sys` field, test whether its values are members of each `Comm`
  table's id set. Reject matches that are only explained by overlapping id
  ranges; confirm with semantic samples (parameter name ↔ unit ↔ formula).
- Reproduce with:

```powershell
python tools/yds_db.py --decode-sys --limit 1 "C:\Program Files\YDS\InstImage\DB"
python -m unittest tests.test_yds_db
```

## 2. `Sys` record field map

Offsets are identical in all 28 files (descriptor ids 1–37).

| id | off | len | name | meaning | confidence |
| ---: | ---: | ---: | --- | --- | --- |
| 1 | 0 | 1 | `lead` | constant `1` in every record | `VERIFIED` |
| 2 | 1 | 2 | `flags` | row/display flag bits | `CANDIDATE` |
| 3 | 3 | 1 | `row_class` | small class byte (`1`, `4`, `128`, …) | `UNKNOWN` |
| 4 | 4 | 2 | `item_id` | → `SEItem` parameter name | `IDENTIFIED` |
| 5 | 6 | 1 | `channel` | small source/selector byte, not a linear offset | `CANDIDATE` |
| 6 | 7 | 1 | `kind` | `1` or `2` | `UNKNOWN` |
| 7 | 8 | 2 | `conversion_id` | → `SEConv` / `SEAct` / `SEBit` (see §4) | `IDENTIFIED` |
| 8 | 10 | 2 | `format_id` | → `SEForm` printf format | `IDENTIFIED` |
| 9 | 12 | 2 | `unit_id` | → `SEUnit` display unit | `IDENTIFIED` |
| 10–23 | 14–27 | 1 each | `f10`…`f23` | display/aux bytes, mostly `0xFF` | `UNKNOWN` |
| 24–31 | 28–42 | 2 each | `bit7`…`bit0` | → `SEBit` diagnostic slots, MSB first | `IDENTIFIED` |
| 32 | 44 | 4 | `max` | display maximum (float) | `IDENTIFIED` |
| 33 | 48 | 4 | `min` | display minimum (float) | `IDENTIFIED` |
| 34 | 52 | 4 | `step` | display step/granularity (float) | `IDENTIFIED` |
| 35 | 56 | 1 | `style` | small display-style byte | `UNKNOWN` |
| 36 | 57 | 2 | `raw_hi` | raw upper bound/scale | `CANDIDATE` |
| 37 | 59 | 2 | `raw_lo` | raw lower bound/scale | `CANDIDATE` |

## 3. Referential integrity (whole corpus)

| reference | resolved / total | rate |
| --- | ---: | ---: |
| `item_id` → `SEItem` | 2,106 / 2,106 | 100.00% |
| `format_id` → `SEForm` | 1,346 / 1,346 | 100.00% |
| `unit_id` → `SEUnit` | 1,504 / 1,504 | 100.00% |
| `bit7..bit0` → `SEBit` | 898 / 922 | 97.40% |
| numeric `conversion_id` → `SEConv` | 1,334 / 1,346 | 99.11% |
| status `conversion_id` → `SEBit` | 157 / 157 | 100.00% |
| action `conversion_id` → `SEAct` | 829 / 829 | 100.00% |

The 24 unresolved bit slots are only two values, `33` (20×) and `12311`
(4×), which are absent from `SEBit`; they are data gaps, not model failures.
The 12 unresolved numeric conversions are all `conversion_id = 32`, an id
that `SEConv` skips (its ids are `0..25` then `33..69`).

## 4. Row taxonomy and the polymorphic `f7`

`f7` is a single `u16` whose target table depends on the row:

| row kind | discriminator | `f7` target | example |
| --- | --- | --- | --- |
| numeric monitor | `format_id != 0xFFFF` | `SEConv` | Engine speed → `X` |
| status / section header | `f7 >= 0x1000` | `SEBit` | Oil press switch → `0x1006` |
| action / actuator test | otherwise | `SEAct` | Ignite ignition coil #1 → `77` |

The overlap between `SEConv` (`0..69`) and `SEAct` (`0..102`) is resolved by
the presence of a display format, not by the numeric value alone.

Semantic confirmation of `SEConv` (per-row examples; the **same parameter can
use a different `SEConv` per model file**, e.g. Engine speed is `X` in
`SE0002` but `X*50` in `SE0000`, so no conversion is global):

| item | `f7` | `SEConv` | unit |
| --- | ---: | --- | --- |
| Engine speed | 0 | `X` | r/min |
| Fuel injection duration | 7 / 15 | `X*4/1000` / `X/1000` | ms |
| Battery voltage | 8 | `X/10` | V |
| TPS voltage | 10 | `X*5/1024` | V |
| Water temperature | 24 | `X-40` | °C |
| Vehicle speed | 68 / 69 | `X/100*3.6` / `X/100*2.237` | km/h, mph |

Semantic confirmation of `SEAct`: action rows have no format and no unit, and
their `f7` resolves to an `SEAct` record (for example `77` = "Ignite ignition
coil #1", `89` = "Operate electric fuel pump").

## 5. Diagnostic slots `bit7..bit0`

The eight `f24..f31` fields are an eight-slot MSB-first table. In `SE0002`
record 28 the slots are:

```
bit7 bit6 bit5 bit4 bit3 bit2 bit1 bit0
4103 4102  --  4101 4100 4099 4098 4097
```

The ids encode `(page << 8) | slot`; `0x1000`, `0x1100`, … are page headers
(section rows with an empty item), and `0x1001..` are individual tests. `--`
means "no test in this slot" (`0xFFFF`).

## 6. `SEBit` record grammar

`SEBit` is the diagnostic test table (1,083 records, 15 bytes). Its descriptor
ids are `2816..2823`:

| field | off | len | meaning | evidence |
| ---: | ---: | ---: | --- | --- |
| 2816 | 0 | 2 | id | `(page << 8) | slot` |
| 2817 | 2 | 1 | attribute byte | values `0x80..0xA9`; `UNKNOWN` |
| 2818 | 3 | 2 | `SEItem` | tested component (e.g. `Pulser coil`) |
| 2819 | 5 | 2 | `SESwitch` | status pair (`Normal / Irregular`) |
| 2820 | 7 | 2 | `SEItem` | related/second component |
| 2821 | 9 | 2 | `SEMess` | troubleshooting step 1 |
| 2822 | 11 | 2 | `SEMess` | troubleshooting step 2 |
| 2823 | 13 | 2 | `SEMess` | troubleshooting step 3 |

`2818` resolves into `SEItem` for 63/63 distinct values. `2821..2823`
resolve into `SEMess` for 45/45, 20/20 and 24/24 distinct values
respectively. Decoded example (`SEBit` id `0x1003`): `Throttle position
sensor`, `Normal    Irregular`, plus three "check the sensor / wiring /
resistance" messages.

## 7. `SEAct` record grammar (`CANDIDATE`)

`SEAct` has 97 records of 25 bytes; descriptor ids `2304..2316`.

| field | off | len | observation |
| ---: | ---: | ---: | --- |
| 2304 | 0 | 2 | id (`0..20`, `27..102`) |
| 2305 | 2 | 2 | small code, likely channel/offset (`CANDIDATE`) |
| 2306–2312 | 4–16 | 2 each | references to `SEBit` pages `0x1000`…`0x5000` |
| 2313 | 18 | 1 | attribute byte (`0x80`/`0x81`) |
| 2314–2316 | 19–23 | 2 each | further `SEBit` page references |

The exact semantics of the `SEAct` → `SEBit` links are `CANDIDATE`; they look
like "related diagnostic tests to offer after this action".

## 8. `Comm` text-table namespaces (`IDENTIFIED` ids, `CANDIDATE` meaning)

`SEItem` id high byte groups the labels:

| namespace | count | sample |
| --- | ---: | --- |
| `0x00` | 178 | monitor parameters (`Engine speed`) |
| `0x0F` | 16 | `LPS_PORT(main)` grouping |
| `0x90` | 63 | ignition coils (`Spark ignition coil #1`) |
| `0xA0` | 74 | sensors (`Water temp sensor`) |
| `0xC0` | 22 | sensors, second group |
| `0xD0` | 16 | RPM bands (`1000 - 2000 r/min`) |
| `0xE0` | 1 | `Time before engine stop` |

`SEMess` high byte groups messages: `0x00` actions, `0x10` preconditions,
`0x20` warnings, `0x30` completion notes, `0x40` error conditions, `0x50`
safety notes, `0xA0` fault descriptions, `0xB0` troubleshooting steps.
`SESwitch` uses `0x1001..0x1006` for labelled state pairs.

## 9. Remaining candidates and unknowns

- `f5` is a small source/selector byte, `CANDIDATE` only. It is **not** a
  clean frame offset: for the same parameter it varies by model file and can
  be `0xFF` (engine speed `0`/`255`; battery voltage `5`/`6`/`8`/`255`; water
  temperature `64`; TPS sensors `18`/`20`/`255`). The earlier "linear channel
  index" reading is rejected. What it selects (data source, ECU page or
  acquisition mode) needs loader evidence.
- `f36`/`f37` behave like a **raw display range** for some rows: battery
  `SE0000` record 10 `(218, 164)` under `X*5/256*3.75` → `(16.0 V, 12.0 V)`;
  TPS sensor 1 `SE0007` record 3 `(983, 71)` under `X*5/1024` →
  `(4.80 V, 0.35 V)`. The values are absent for many rows and not monotonic
  for temperature rows, so the exact rule is `CANDIDATE`.
- `f2` flag bits and `f3`/`f6`/`f35` are `UNKNOWN`.
- `SEBit.2817` attribute byte and `SEAct` link semantics are `CANDIDATE`.
- Confirmation against the `YDS.exe` loader (`0x411CD0`, `0x4A7B90`) is still
  open.
- No ECU protocol, IOCTL code or hardware behaviour is asserted here.

## 10. Role in the project

This result converts the YDS database from "opaque proprietary blobs" into a
readable catalogue of:

- monitor parameters (name, unit, format, conversion, min/max/step),
- actuator tests,
- diagnostic status tests with troubleshooting text,
- screen/group structure (`Sys` files and `SEBit` pages).

It is still **data-level** knowledge. It does not prove the ECU command
protocol or the physical sensor wiring.
