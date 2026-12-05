"""Parse Yamaha YDS 1.33 database container files (``*.dbf``).

The YDS installation ships *System* databases (``DB\\Sys``) and *Comm*
databases (``DB\\Comm``).  This module recovers the on-disk container that is
shared by those files.  It is a pure, read-only parser; it never modifies an
input file.

Evidence and confidence
-----------------------
* Common 80-byte header, container header, descriptor table and record layout:
  ``VERIFIED`` for 37 of the 40 shipped ``.dbf`` files (exact size equation,
  see :func:`parse_container`).
* Text encoding (ASCII with bit 7 mostly set, ``0xA0`` = space,
  ``0xAA`` = ``*``): ``CANDIDATE``; validated against human-readable
  item/unit/message strings.
* ``Sys`` record cross-references (``f4`` → ``SEItem``, ``f8`` → ``SEForm``,
  ``f9`` → ``SEUnit``, ``f24..f31`` → ``SEBit``, and ``f7`` → ``SEConv`` /
  ``SEAct`` / ``SEBit`` by row kind): ``IDENTIFIED`` from referential-integrity
  tests over all 2,334 shipped ``Sys`` records.  The loader-level confirmation
  against ``YDS.exe`` routines is still open.
* Exact ECU signal mapping and the raw meaning of ``f5``/``f36``/``f37``:
  ``CANDIDATE``/``UNKNOWN``.  Nothing here talks to hardware.

The three files that do not follow the fixed-record container
(``SEByte.dbf``, ``SEMap.dbf``, ``SEPat.dbf``) are reported as non-conforming.
``SEMap.dbf`` additionally contains little-endian ``float32`` tables, which are
a separate observation and not part of the container contract.

Usage::

    python tools/yds_db.py "C:\\Program Files\\YDS\\InstImage\\DB"
    python tools/yds_db.py --json "C:\\Program Files\\YDS\\InstImage\\DB\\Sys\\SE0000.dbf"
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterator

HEADER_SIZE = 0x50
CONTAINER_OFFSET = 0x50
DESCRIPTOR_SIZE = 6
PLACEHOLDER_BYTE = 0xAA  # decodes to "*" under the 7-bit mask
TERMINATOR_ID = 0xFFFF
PLACEHOLDER_ID = 0
TERMINATOR = b"\xff\xff"


def _u16(data: bytes, offset: int) -> int:
    return struct.unpack_from("<H", data, offset)[0]


def _text(raw: bytes) -> str:
    """Decode a fixed-width text field (ASCII with the high bit set)."""
    return "".join(chr(b & 0x7F) for b in raw).rstrip(" \x00")


def decode_text(raw: bytes) -> str:
    """Decode YDS text bytes.

    Shipped strings use ASCII with bit 7 set on most characters
    (``A`` = ``0xC1``, space = ``0xA0``).  Masking bit 7 recovers the text and
    also tolerates characters stored without the high bit (for example the
    digit ``1`` appears as plain ``0x31`` in one item string).

    ``0xAA`` is **not** padding: it decodes to ``"*"`` and is used for
    placeholder rows (id ``0``) such as ``"******"``.  ``0xA0`` is the space
    character and is stripped as trailing padding.
    """
    return _text(raw)


@dataclass(frozen=True)
class DbHeader:
    filename: str
    tag1: str
    tag2: str
    code: str
    flags: bytes
    date: str
    version: str
    reserved: bytes
    description: str


def parse_header(data: bytes) -> DbHeader:
    """Parse the 80-byte common header (offsets 0x00..0x4F)."""
    if len(data) < HEADER_SIZE:
        raise ValueError(f"file too small for a YDS header: {len(data)} bytes")
    return DbHeader(
        filename=_text(data[0x00:0x0C]),
        tag1=_text(data[0x0C:0x16]),
        tag2=_text(data[0x16:0x20]),
        code=_text(data[0x20:0x27]),
        flags=data[0x27:0x2C],
        date=_text(data[0x2C:0x35]),
        version=_text(data[0x35:0x3D]),
        reserved=data[0x3D:0x41],
        description=_text(data[0x41:0x50]),
    )


@dataclass(frozen=True)
class FieldDescriptor:
    field_id: int
    offset: int
    length: int


@dataclass
class Container:
    """Fixed-record container recovered from a YDS ``.dbf`` file."""

    record_count: int
    record_size: int
    field_count: int
    descriptor_size: int
    descriptors: list[FieldDescriptor]
    records_offset: int
    records_end: int
    trailing_bytes: int
    conforming: bool
    reasons: list[str]

    @property
    def span(self) -> int:
        return max((d.offset + d.length for d in self.descriptors), default=0)


def parse_container(data: bytes) -> Container:
    """Parse and validate the container starting at offset 0x50.

    The container is::

        0x50  u16 record_count
        0x52  u16 record_size
        0x54  u16 field_count
        0x56  u16 descriptor_size   (observed == 6)
        0x58  field_count * descriptor_size bytes:
                  u16 field_id, u16 offset, u16 length
        0x58 + field_count*descriptor_size:
              record_count * record_size bytes of records

    A conforming file satisfies the exact size equation

        len(data) == 0x58 + field_count*descriptor_size
                     + record_count*record_size + N

    with ``N`` in ``{0, 1, 2}`` (an optional ``0xFFFF`` terminator / pad).
    """
    if len(data) < CONTAINER_OFFSET + 8:
        raise ValueError(f"file too small for a YDS container: {len(data)} bytes")
    record_count = _u16(data, 0x50)
    record_size = _u16(data, 0x52)
    field_count = _u16(data, 0x54)
    descriptor_size = _u16(data, 0x56)

    reasons: list[str] = []
    descriptors: list[FieldDescriptor] = []
    table_end = 0x58 + field_count * descriptor_size
    if descriptor_size == DESCRIPTOR_SIZE and table_end <= len(data):
        for i in range(field_count):
            base = 0x58 + i * descriptor_size
            descriptors.append(
                FieldDescriptor(
                    field_id=_u16(data, base),
                    offset=_u16(data, base + 2),
                    length=_u16(data, base + 4),
                )
            )
    if descriptor_size != DESCRIPTOR_SIZE:
        reasons.append(f"descriptor_size={descriptor_size} (expected 6)")

    records_offset = table_end
    records_end = records_offset + record_count * record_size
    trailing = len(data) - records_end
    if records_end > len(data):
        reasons.append("record table exceeds file size")
    if trailing not in (0, 1, 2):
        reasons.append(f"trailing_bytes={trailing} (expected 0..2)")

    if descriptors:
        offsets = [d.offset for d in descriptors]
        ids = [d.field_id for d in descriptors]
        if any(b < a for a, b in zip(offsets, offsets[1:])):
            reasons.append("descriptor offsets are not monotonic")
        if any(b != a + 1 for a, b in zip(ids, ids[1:])):
            reasons.append("descriptor ids are not sequential")
        span = max(d.offset + d.length for d in descriptors)
        if span > record_size:
            reasons.append(f"descriptor span {span} > record_size {record_size}")

    return Container(
        record_count=record_count,
        record_size=record_size,
        field_count=field_count,
        descriptor_size=descriptor_size,
        descriptors=descriptors,
        records_offset=records_offset,
        records_end=records_end,
        trailing_bytes=trailing,
        conforming=not reasons,
        reasons=reasons,
    )


def iter_records(data: bytes, container: Container) -> Iterator[bytes]:
    """Yield each fixed-size record when the container conforms."""
    if not container.conforming:
        raise ValueError("container does not conform to the fixed-record layout")
    for i in range(container.record_count):
        start = container.records_offset + i * container.record_size
        yield data[start : start + container.record_size]


def record_id(record: bytes) -> int:
    """Return the leading u16 record id, when present."""
    if len(record) < 2:
        raise ValueError("record too small")
    return _u16(record, 0)


def is_terminator(record: bytes) -> bool:
    """True for the trailing ``id == 0xFFFF`` terminator record."""
    return record_id(record) == TERMINATOR_ID


def is_placeholder(record: bytes) -> bool:
    """True for the ``id == 0`` placeholder row (usually all ``0xAA``)."""
    return record_id(record) == PLACEHOLDER_ID


def record_text(record: bytes) -> str:
    """Decode a record whose body (after the 2-byte id) is text."""
    return decode_text(record[2:])


# --- Comm/Sys semantic decoding (Phase 27) --------------------------------
#
# Every ``Sys/*.dbf`` record is 64 bytes with the same 37-field descriptor table.
# Cross-table referential-integrity tests over all 2,334 shipped records show:
#
#   f4  -> SEItem  (parameter name)        2,106/2,106 resolve
#   f8  -> SEForm  (printf number format)   1,346/1,346 resolve
#   f9  -> SEUnit  (display unit)           1,504/1,504 resolve
#   f24..f31 -> SEBit (8 diagnostic slots)    898/922 resolve
#
# ``f7`` is a polymorphic index whose target depends on the row:
#   * numeric row (f8 != 0xFFFF)      -> SEConv conversion formula
#   * status/header row (f7 >= 0x1000) -> SEBit id (page << 8 | slot)
#   * action row (otherwise)          -> SEAct id
# That rule resolves 99.1% (numeric), 100% (status) and 100% (action) of rows.

SYS_FIELD_NAMES = {
    1: "lead",
    2: "flags",
    3: "row_class",
    4: "item_id",
    5: "channel",
    6: "kind",
    7: "conversion_id",
    8: "format_id",
    9: "unit_id",
    10: "f10",
    11: "f11",
    12: "f12",
    13: "f13",
    14: "f14",
    15: "f15",
    16: "f16",
    17: "f17",
    18: "f18",
    19: "f19",
    20: "f20",
    21: "f21",
    22: "f22",
    23: "f23",
    24: "bit7",
    25: "bit6",
    26: "bit5",
    27: "bit4",
    28: "bit3",
    29: "bit2",
    30: "bit1",
    31: "bit0",
    32: "max",
    33: "min",
    34: "step",
    35: "style",
    36: "raw_hi",
    37: "raw_lo",
}

# Diagnostic slots run MSB-first: f24 = bit 7 ... f31 = bit 0.
SYS_BIT_SLOTS = tuple((slot, f"bit{slot}") for slot in range(7, -1, -1))


@dataclass(frozen=True)
class Table:
    """A parsed, conforming fixed-record ``.dbf`` table."""

    path: Path
    header: DbHeader
    container: Container
    records: tuple[bytes, ...]


def load_table(path: Path) -> Table:
    """Read and parse one conforming fixed-record ``.dbf`` table."""
    data = path.read_bytes()
    container = parse_container(data)
    if not container.conforming:
        raise ValueError(f"{path} is not a conforming fixed-record table: {container.reasons}")
    return Table(path, parse_header(data), container, tuple(iter_records(data, container)))


def field_value(record: bytes, descriptor: FieldDescriptor) -> int | float:
    """Extract one descriptor-typed value (u8, u16 or float32) from a record."""
    raw = record[descriptor.offset : descriptor.offset + descriptor.length]
    if len(raw) != descriptor.length:
        raise ValueError("record is shorter than its descriptor")
    if descriptor.length == 1:
        return raw[0]
    if descriptor.length == 2:
        return _u16(raw, 0)
    if descriptor.length == 4:
        return struct.unpack_from("<f", raw, 0)[0]
    raise ValueError(f"unsupported field length {descriptor.length}")


def text_map(table: Table) -> dict[int, str]:
    """Map ``id -> decoded text`` for a text table."""
    return {record_id(record): record_text(record) for record in table.records}


@dataclass
class CommTables:
    """Decoded ``Comm`` tables needed to resolve ``Sys`` references."""

    item: dict[int, str]
    unit: dict[int, str]
    form: dict[int, str]
    conv: dict[int, str]
    switch: dict[int, str]
    mess: dict[int, str]
    bit_item: dict[int, str]
    bit: dict[int, bytes]
    act: dict[int, bytes]


def load_comm_tables(root: Path) -> CommTables:
    """Load the ``Comm`` tables under *root* (the directory containing ``Comm/``)."""
    comm = Path(root) / "Comm"

    def table(name: str) -> Table:
        return load_table(comm / f"{name}.dbf")

    item_table = table("SEItem")
    bit_table = table("SEBit")
    item = text_map(item_table)
    bit_descriptors = {d.field_id: d for d in bit_table.container.descriptors}
    bit_item = {
        record_id(record): item.get(field_value(record, bit_descriptors[2818]), "")
        for record in bit_table.records
    }
    return CommTables(
        item=item,
        unit=text_map(table("SEUnit")),
        form=text_map(table("SEForm")),
        conv=text_map(table("SEConv")),
        switch=text_map(table("SESwitch")),
        mess=text_map(table("SEMess")),
        bit_item=bit_item,
        bit={record_id(record): record for record in bit_table.records},
        act={record_id(record): record for record in table("SEAct").records},
    )


def decode_sys_record(
    record: bytes, container: Container, tables: CommTables | None = None
) -> dict:
    """Decode one 64-byte ``Sys`` record into named fields.

    With *tables*, cross-references are resolved to human-readable text.  The
    returned ``reference`` describes which table ``f7`` points into; for
    ``SEConv`` it carries the formula, for ``SEBit`` the diagnostic item name.
    """
    descriptors = {d.field_id: d for d in container.descriptors}
    values: dict[str, int | float | None] = {}
    for field_id, name in SYS_FIELD_NAMES.items():
        descriptor = descriptors.get(field_id)
        values[name] = None if descriptor is None else field_value(record, descriptor)

    out = dict(values)
    if tables is None:
        return out

    item_id = values["item_id"]
    format_id = values["format_id"]
    unit_id = values["unit_id"]
    conversion_id = values["conversion_id"]

    out["item"] = tables.item.get(item_id) if item_id not in (None, 0xFFFF) else None
    out["format"] = tables.form.get(format_id) if format_id not in (None, 0xFFFF) else None
    out["unit"] = tables.unit.get(unit_id) if unit_id not in (None, 0xFFFF) else None

    reference = None
    if conversion_id not in (None, 0xFFFF):
        if format_id != 0xFFFF:
            reference = {
                "table": "SEConv",
                "id": conversion_id,
                "formula": tables.conv.get(conversion_id),
            }
        elif conversion_id >= 0x1000:
            reference = {
                "table": "SEBit",
                "id": conversion_id,
                "item": tables.bit_item.get(conversion_id),
            }
        else:
            reference = {"table": "SEAct", "id": conversion_id}
    out["reference"] = reference

    bits = []
    for slot, name in SYS_BIT_SLOTS:
        bit_id = values[name]
        if bit_id not in (None, 0xFFFF):
            bits.append(
                {"slot": slot, "id": bit_id, "item": tables.bit_item.get(bit_id)}
            )
    out["bits"] = bits
    return out


def summarize(data: bytes) -> dict:
    """Return a JSON-serialisable summary of one database file."""
    header = parse_header(data)
    container = parse_container(data)
    out = {
        "size": len(data),
        "header": asdict(header),
        "container": {
            "record_count": container.record_count,
            "record_size": container.record_size,
            "field_count": container.field_count,
            "descriptor_size": container.descriptor_size,
            "records_offset": container.records_offset,
            "records_end": container.records_end,
            "trailing_bytes": container.trailing_bytes,
            "conforming": container.conforming,
            "reasons": container.reasons,
            "descriptors": [asdict(d) for d in container.descriptors],
        },
    }
    # Header flags are binary; keep them printable in JSON output.
    out["header"]["flags"] = header.flags.hex()
    out["header"]["reserved"] = header.reserved.hex()
    return out


def summarize_path(path: Path) -> dict:
    return {"path": str(path), **summarize(path.read_bytes())}


def _iter_dbf(root: Path) -> Iterator[Path]:
    yield from sorted(p for p in root.rglob("*") if p.suffix.lower() == ".dbf")


def _find_db_root(target: Path) -> Path:
    if (target / "Comm").is_dir() and (target / "Sys").is_dir():
        return target
    if (target.parent / "Comm").is_dir():
        return target.parent
    raise SystemExit(f"cannot find a Comm/Sys DB root at or above {target}")


def _decode_sys_cli(target: Path, limit: int) -> int:
    root = _find_db_root(target)
    tables = load_comm_tables(root)
    sys_dir = root / "Sys"
    files = sorted(sys_dir.glob("*.dbf"))
    if not files:
        print(f"no Sys .dbf files under {sys_dir}", file=sys.stderr)
        return 1
    out = []
    for path in files:
        table = load_table(path)
        records = table.records[:limit] if limit else table.records
        out.append(
            {
                "path": str(path),
                "rows": [decode_sys_record(r, table.container, tables) for r in records],
            }
        )
    print(json.dumps(out, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="a .dbf file or a directory to scan recursively")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument(
        "--decode-sys",
        action="store_true",
        help="decode Sys records using the Comm reference tables (path is the DB root or Sys/)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="with --decode-sys, decode at most N records per file (0 = all)",
    )
    args = parser.parse_args(argv)

    target = Path(args.path)
    if args.decode_sys:
        return _decode_sys_cli(target, args.limit)

    paths = [target] if target.is_file() else list(_iter_dbf(target))
    if not paths:
        print(f"no .dbf files found under {target}", file=sys.stderr)
        return 1

    summaries = [summarize_path(p) for p in paths]
    if args.json:
        print(json.dumps(summaries, indent=2))
        return 0

    conforming = sum(1 for s in summaries if s["container"]["conforming"])
    print(f"{'file':14s} {'size':>6s} {'recs':>5s} {'rsz':>4s} {'fcnt':>4s} "
          f"{'start':>6s} {'end':>6s} {'trail':>5s}  ok  description")
    for s in summaries:
        c = s["container"]
        h = s["header"]
        print(
            f"{Path(s['path']).name:14s} {s['size']:6d} {c['record_count']:5d} "
            f"{c['record_size']:4d} {c['field_count']:4d} {c['records_offset']:6d} "
            f"{c['records_end']:6d} {c['trailing_bytes']:5d}  "
            f"{'Y' if c['conforming'] else 'N':2s}  {h['description']}"
        )
    print(f"\nconforming containers: {conforming}/{len(summaries)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
