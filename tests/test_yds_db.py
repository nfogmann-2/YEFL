from __future__ import annotations

import importlib.util
import struct
import unittest
from pathlib import Path

_TOOL = Path(__file__).resolve().parent.parent / "tools" / "yds_db.py"
_spec = importlib.util.spec_from_file_location("yds_db", _TOOL)
assert _spec and _spec.loader
yds_db = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(yds_db)

_YDS_DB = Path(r"C:\Program Files\YDS\InstImage\DB")


def build_db(
    *,
    filename: str = "TEST.dbf",
    record_count: int = 3,
    record_size: int = 8,
    descriptors: tuple[tuple[int, int, int], ...] = ((1, 0, 2), (2, 2, 4)),
    descriptor_size: int = 6,
    records: bytes | None = None,
    trailing: bytes = b"\xff\xff",
) -> bytes:
    header = bytearray(0x50)
    header[0x00:0x0C] = filename.ljust(12)[:12].encode("ascii")
    header[0x0C:0x16] = b"TAG0000001"
    header[0x16:0x20] = b"F-0000-001"
    header[0x20:0x27] = b"SE00000"
    header[0x27:0x2C] = b"\x01\x02\x03\x04\x05"
    header[0x2C:0x35] = b"20260101 "
    header[0x35:0x3D] = b"9.99.0.1"
    header[0x41:0x50] = b"Synthetic File ".ljust(15)[:15]

    out = bytearray(header)
    out += struct.pack("<HHHH", record_count, record_size, len(descriptors), descriptor_size)
    for field_id, offset, length in descriptors:
        out += struct.pack("<HHH", field_id, offset, length)
    if records is None:
        records = b"".join(bytes([i]) * record_size for i in range(record_count))
    assert len(records) == record_count * record_size
    out += records
    out += trailing
    return bytes(out)


class HeaderTests(unittest.TestCase):
    def test_header_fields(self):
        header = yds_db.parse_header(build_db())
        self.assertEqual(header.filename, "TEST.dbf")
        self.assertEqual(header.tag1, "TAG0000001")
        self.assertEqual(header.tag2, "F-0000-001")
        self.assertEqual(header.code, "SE00000")
        self.assertEqual(header.date, "20260101")
        self.assertEqual(header.version, "9.99.0.1")
        self.assertEqual(header.description, "Synthetic File")

    def test_too_small(self):
        with self.assertRaises(ValueError):
            yds_db.parse_header(b"\x00" * 10)


class TextTests(unittest.TestCase):
    def test_high_bit_ascii(self):
        self.assertEqual(yds_db.decode_text(bytes([0xC5, 0xEE, 0xA0, 0xF3])), "En s")

    def test_asterisk_placeholder(self):
        self.assertEqual(yds_db.decode_text(b"\xaa\xaa\xaa"), "***")

    def test_mixed_high_bit_and_plain_ascii(self):
        # Digits may be stored without bit 7 (0x31 vs 0xB1).
        self.assertEqual(yds_db.decode_text(b"\xb0\x31\xb0"), "010")

    def test_trailing_padding_removed(self):
        self.assertEqual(yds_db.decode_text(b"\xc1\xa0\xa0\xa0"), "A")


class ContainerTests(unittest.TestCase):
    def test_conforming(self):
        data = build_db()
        container = yds_db.parse_container(data)
        self.assertTrue(container.conforming, container.reasons)
        self.assertEqual(container.record_count, 3)
        self.assertEqual(container.record_size, 8)
        self.assertEqual(container.field_count, 2)
        self.assertEqual(container.descriptor_size, 6)
        self.assertEqual(container.records_offset, 0x58 + 2 * 6)
        self.assertEqual(container.records_end, container.records_offset + 3 * 8)
        self.assertEqual(container.trailing_bytes, 2)
        self.assertEqual(container.span, 6)
        self.assertEqual([(d.field_id, d.offset, d.length) for d in container.descriptors], [(1, 0, 2), (2, 2, 4)])

    def test_record_size_too_small_is_rejected(self):
        data = build_db(record_size=4)
        container = yds_db.parse_container(data)
        self.assertFalse(container.conforming)
        self.assertTrue(any("span" in r for r in container.reasons))
        with self.assertRaises(ValueError):
            list(yds_db.iter_records(data, container))

    def test_bad_trailing_is_rejected(self):
        data = build_db(trailing=b"\x00\x00\x00")
        container = yds_db.parse_container(data)
        self.assertFalse(container.conforming)
        self.assertTrue(any("trailing" in r for r in container.reasons))

    def test_wrong_descriptor_size_is_rejected(self):
        data = build_db(descriptor_size=4)
        container = yds_db.parse_container(data)
        self.assertFalse(container.conforming)

    def test_iter_records_and_text(self):
        text = b"\xc5\xee\xe7"  # "Eng"
        records = bytes([1, 0]) + text + b"\xa0" * 3
        records += bytes([0, 0]) + b"\xaa" * 6
        records += bytes([3, 0]) + b"\xa0" * 6
        data = build_db(record_count=3, record_size=8, records=records)
        container = yds_db.parse_container(data)
        got = list(yds_db.iter_records(data, container))
        self.assertEqual(len(got), 3)
        self.assertEqual(yds_db.record_id(got[0]), 1)
        self.assertEqual(yds_db.record_text(got[0]), "Eng")
        self.assertEqual(yds_db.record_text(got[1]), "******")
        self.assertFalse(yds_db.is_terminator(got[0]))
        self.assertTrue(yds_db.is_placeholder(got[1]))


@unittest.skipUnless(_YDS_DB.is_dir(), "YDS installation not present")
class RealDatabaseTests(unittest.TestCase):
    """Structural assertions against the shipped YDS 1.33 database."""

    def test_container_rate(self):
        paths = sorted(_YDS_DB.rglob("*.dbf"))
        self.assertEqual(len(paths), 40)
        conforming = 0
        for path in paths:
            if yds_db.parse_container(path.read_bytes()).conforming:
                conforming += 1
        self.assertEqual(conforming, 37)

    def test_se0000_shape(self):
        data = (_YDS_DB / "Sys" / "SE0000.dbf").read_bytes()
        container = yds_db.parse_container(data)
        self.assertTrue(container.conforming, container.reasons)
        self.assertEqual((container.record_count, container.record_size, container.field_count), (80, 64, 37))
        self.assertEqual(container.records_offset, 0x136)
        self.assertEqual(container.trailing_bytes, 2)

    def test_se_item_text(self):
        data = (_YDS_DB / "Comm" / "SEItem.dbf").read_bytes()
        container = yds_db.parse_container(data)
        self.assertTrue(container.conforming, container.reasons)
        records = list(yds_db.iter_records(data, container))
        self.assertEqual(yds_db.record_text(records[1]), "Engine speed")
        self.assertTrue(yds_db.is_placeholder(records[0]))
        self.assertEqual(set(yds_db.record_text(records[0])), {"*"})
        self.assertTrue(yds_db.is_terminator(records[-1]))
        self.assertEqual(yds_db.record_text(records[2]), "Fuel pressure (5.010.8)")


if __name__ == "__main__":
    unittest.main()
