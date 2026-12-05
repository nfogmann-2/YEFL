# YDS 1.33 Database Container Format

**Date:** 2026-12-05
**Scope:** `C:\Program Files\YDS\InstImage\DB` and
`C:\Users\Public\Documents\YDIS\DB` (identical file sets, verified by SHA-256).
**Tool:** `tools/yds_db.py`
**Tests:** `tests/test_yds_db.py`
**Confidence:** common header and fixed-record container `VERIFIED` for 37/40
files; text encoding `CANDIDATE`; field/record semantics `UNKNOWN`.

This report **supersedes** the earlier claim (in the untracked
`full_reverse_engineering/DATABASE_FORMAT.md`) that a database file begins with
an "82-byte primary header + 8-byte secondary header + N×12-byte entries".
That model is `REJECTED` for the on-disk file container: it does not satisfy
the file size of any sampled database (for example `SE0000.dbf`, 5,432 bytes,
would end after only ~200 bytes under the old model). The loader routine
`FUN_00411CD0` may parse an in-memory structure that resembles the old
description; it is not the file header. See §7.

## 1. Evidence base

* 40 shipped `*.dbf` files: 12 in `DB\Comm`, 28 in `DB\Sys`.
* The `InstImage\DB` and `Public\Documents\YDIS\DB` trees are byte-identical
  (all 40 SHA-256 values match).
* Every structural claim below was computed directly from the shipped files
  with `tools/yds_db.py`; no firmware, no hardware, and no loader code was
  required to establish the container.

## 2. Common 80-byte header (`0x00`–`0x4F`)

All 40 files share this header. The `filename` field matched the on-disk name
in **40/40** files.

| Offset | Size | Field | Observed example (`SEItem.dbf`) | Confidence |
| --- | ---: | --- | --- | --- |
| `0x00` | 12 | file name, space-padded | `SEItem.dbf  ` | `VERIFIED` |
| `0x0C` | 10 | build tag 1 | `F007T90878` | `VERIFIED` (field), `UNKNOWN` (meaning) |
| `0x16` | 10 | build tag 2 | `F-9302-116` | `VERIFIED` (field), `UNKNOWN` (meaning) |
| `0x20` | 7 | build/code string | `SE06121` | `VERIFIED` (field), `UNKNOWN` (meaning) |
| `0x27` | 5 | binary flags / digest | `10 10 7f 39 ed` | `UNKNOWN` |
| `0x2C` | 9 | date `YYYYMMDD` + space | `20061209 ` | `CANDIDATE` (calendar-shaped) |
| `0x35` | 8 | version `x.y.z.w` | `1.73.0.0` | `CANDIDATE` |
| `0x3D` | 4 | zero padding | `00 00 00 00` | `VERIFIED` (always zero) |
| `0x41` | 15 | description, space-padded | `Item File      ` | `VERIFIED` |

Observed descriptions: `Actuator File`, `Anybit File`, `Bit Diag File`,
`ByteDiag File`, `Convert File`, `Form File`, `Item File`, `Map File`,
`Message File`, `Pattern File`, `Switch File`, `Unit File`, `System File`.

The date/version fields vary per file and track the shipped build (e.g.
`SE0000.dbf` → `20030616`, `1.60.0.0`; `SE0018.dbf` → `20091001`,
`1.85.0.0`). This is consistent with per-file build metadata, but the exact
semantics are `CANDIDATE`.

## 3. Fixed-record container (`0x50` onward)

```
0x50  u16  record_count
0x52  u16  record_size            (bytes per record)
0x54  u16  field_count
0x56  u16  descriptor_size        (observed: always 6)
0x58  field_count * 6 bytes       field descriptors:
         u16 field_id, u16 offset, u16 length
0x58 + field_count*6              record_count * record_size bytes of records
...                               optional 0xFFFF terminator (0, 1 or 2 bytes)
```

Exact size equation (validated in `parse_container`):

```
len(file) == 0x58 + field_count*6 + record_count*record_size + N
              where N ∈ {0, 1, 2}
```

Worked examples:

| File | `0x58+field*6` | `+ records` | `+ N` | File size |
| --- | ---: | ---: | ---: | ---: |
| `Sys\SE0000.dbf` | `0x136` = 310 | `80×64` = 5,120 | 2 | **5,432** ✓ |
| `Comm\SEItem.dbf` | 100 | `371×32` = 11,872 | 2 | **11,974** ✓ |
| `Comm\SEAct.dbf` | 166 | `97×25` = 2,425 | 2 | **2,593** ✓ |
| `Comm\SEMess.dbf` | 100 | `283×102` = 28,866 | 2 | **28,968** ✓ |

**Result: 37/40 files satisfy the equation and all descriptor invariants**
(monotonic offsets, sequential field ids, descriptor span ≤ record size).

All 28 `Sys` files use `record_size = 64`, `field_count = 37`, and the same 37
descriptors (offsets `0,1,3,4,6,7,8,10,…`; span 61 ≤ 64). Only
`record_count` varies per file.

## 4. Text encoding (`CANDIDATE`)

Text is ASCII with bit 7 set on most characters; `0xA0` therefore decodes to a
space. Masking bit 7 is the robust rule because at least one digit is stored as
plain ASCII (`0x31` = `1`) in `SEItem` record 2. `0xAA` decodes to `*` and is
used for placeholder rows (id `0`) such as `******`; it is **not** padding.
`decode_text` masks bit 7 and strips trailing spaces/NULs.

Verified decoded samples:

| File | Record | Decoded text |
| --- | ---: | --- |
| `Comm\SEItem.dbf` | 1 | `Engine speed` |
| `Comm\SEItem.dbf` | 2 | `Fuel pressure (5.010.8)` |
| `Comm\SEItem.dbf` | 3 | `Atmospheric pressure` |
| `Comm\SEItem.dbf` | 4 | `Ignition timing` |
| `Comm\SEUnit.dbf` | 2 | `r/min` |
| `Comm\SEUnit.dbf` | 3 | `MPa` |
| `Comm\SEUnit.dbf` | 4 | `HPa` |
| `Comm\SEForm.dbf` | 0 | `%2.0f` |
| `Comm\SEForm.dbf` | 3 | `%5.1f` |
| `Comm\SEMess.dbf` | 1 | `Ignition coil #1 selected.` |
| `Comm\SESwitch.dbf` | 1 | `ON        OFF` |
| `Comm\SESwitch.dbf` | 2 | `Yes       No` |
| `Comm\SEItem.dbf` | 0 | `******************************` (id 0 placeholder) |
| `Comm\SEItem.dbf` | 370 | `` (id 65535 terminator) |

For text-bearing Comm files a record is `u16 id` followed by fixed-width text
(`record_size - 2` bytes). The `id` values are small sequential indices
(`0,1,2,…`) and are not yet mapped to ECU signals; any such mapping is
`UNKNOWN`.

### 4.1 Record-id conventions (`CANDIDATE`)

Two sentinel ids are consistent across the text tables:

- `id = 0` is a **placeholder row**; its body is filled with `0xAA`, which
  decodes to `*` (for example `SEItem` record 0 is `******************************`).
- `id = 0xFFFF` is a **terminator record**; its body is empty. This is a record
  inside the table, distinct from the optional 2-byte `0xFF 0xFF` file trailer.

`SEUnit` ids run `0..22` and `SEForm` ids run `0..16`, each followed by the
`0xFFFF` terminator. `SEConv` has 63 records with ids `0..25` and `33..69`
(ids `26..32` are absent); its bodies are formula strings that operate on `X`,
for example:

| id | Formula |
| ---: | --- |
| 1 | `X*25` |
| 2 | `(X*5/256-0.5)*7.84/4` |
| 3 | `X*5/256*760*1.33/4` |
| 4 | `X-30` |
| 8 | `X/10` |
| 69 | `X/100*2.237` |

These strings are `VERIFIED` as file contents; whether they are evaluation
expressions, display conversions, or documentation text is `CANDIDATE`.

`SESwitch` uses a small **id namespace** in the high byte: ids `1..3` for the
generic `ON/OFF`, `Yes/No` pairs, then ids `0x1001..0x1006` (4097–4102) for
labelled states such as `Normal/Irregular` and `Off/Operating`. The namespace
meaning is `UNKNOWN`.

## 5. System records (`Sys\*.dbf`)

`Sys` records are **not** text records. Each is 64 bytes interpreted through the
37 shared field descriptors. Bytes `0x00`–`0x1F` are small integers/flags
(mostly `0xFF` sentinels), and several 4-byte fields are little-endian
`float32` values. Example from `SE0000.dbf`, record 0:

| Field | Offset | Length | Raw bytes | Interpretation |
| --- | ---: | ---: | --- | --- |
| 2 | 1 | 2 | `40 00` | integer 64 |
| 7 | 8 | 2 | `0b 00` | integer 11 |
| 32 | 44 | 4 | `00 c0 da 45` | float32 ≈ 6998.0 |
| 33 | 48 | 4 | `00 00 fa 43` | float32 = 500.0 |
| 34 | 52 | 4 | `00 00 fa 43` | float32 = 500.0 |

The presence of floats and `0xFF` sentinels is `VERIFIED`; the meaning of each
field (identifier, scaling, limit, index, …) is `UNKNOWN` and must be recovered
from the loader code, not guessed from values.

## 6. Non-conforming files (`CANDIDATE` / `UNKNOWN`)

Three Comm files do not follow the fixed-record container and are reported as
non-conforming by the tool:

| File | Header at `0x50` | Observed content |
| --- | --- | --- |
| `SEByte.dbf` | `3, 5, 7, 6` | variable-length byte/bit diagnostic patterns, `0xAA` padding, `0xFFFF` terminators |
| `SEMap.dbf` | `22, 5, 4, 6` | little-endian `float32` tables (see below) |
| `SEPat.dbf` | `4, 11, 5, 6` | pattern strings with `0xAA` fill and `0xFFFF` terminators |

`SEMap.dbf` contains a clean descending `float32` run starting at `0x90` with a
20-byte stride: `99, 95, 91, 87, 83, 79, 75, 71, …` (step `-4`). This is a
`CANDIDATE` calibration/breakpoint map; its record semantics are `UNKNOWN`.

## 7. Correction to the earlier format claim

The earlier untracked note described a Sys DB as
`82-byte primary header + 8-byte secondary header + N×12-byte entries`, with a
`ushort count` at `0x56`. Checked against the shipped files:

* `SE0000.dbf` is 5,432 bytes. Under that model the described region ends near
  byte `0xA2`; the file is not accounted for.
* The real fixed record size for `Sys` files is **64** (not 12), and the field
  count is **37** (not a single 12-byte entry).
* The 6-byte records at `0x58` in `Sys` files are **field descriptors**
  `(field_id, offset, length)`, not database rows.

The likely source of the confusion is `FUN_00411CD0`, which may parse an
in-memory descriptor or a different sub-structure. Any statement about that
routine must be re-derived against the real file layout above. The old claim is
`REJECTED` as a file-container description.

## 8. Reproduction

```powershell
python tools/yds_db.py "C:\Program Files\YDS\InstImage\DB"
python tools/yds_db.py --json "C:\Program Files\YDS\InstImage\DB\Sys\SE0000.dbf"
python -m unittest tests.test_yds_db
```

The parser is read-only and stdlib-only. Structural tests use synthetic
fixtures; assertions against the shipped database are skipped automatically
when the YDS installation is absent.

## 9. Open questions

1. Meaning of header fields `0x27..0x2B` and of the four container fields
   beyond their structural role.
2. Mapping of `SEItem` ids to ECU signals, units (`SEUnit`), formats
   (`SEForm`), conversions (`SEConv`) and messages (`SEMess`).
3. Exact record grammar of `SEByte`, `SEMap`, `SEPat`.
4. Whether the `Sys` field descriptors (37) are fixed for all model years or
   model-specific; all 27 sampled files share them, so this is a
   `CANDIDATE` constant.
5. Cross-check against the YDS loader (`0x411CD0` / `0x4A7B90`) to confirm the
   in-memory layout matches the on-disk container.
