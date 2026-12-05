from __future__ import annotations

import collections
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


class FieldValueTests(unittest.TestCase):
    def test_u8_u16_float(self):
        descriptors = ((1, 0, 1), (2, 1, 2), (3, 3, 4))
        record = bytes([0x2A]) + struct.pack("<H", 0x1234) + struct.pack("<f", 1.5)
        data = build_db(
            record_count=1,
            record_size=7,
            descriptors=descriptors,
            records=record,
            trailing=b"",
        )
        container = yds_db.parse_container(data)
        self.assertTrue(container.conforming, container.reasons)
        got = yds_db.field_value(record, container.descriptors[0])
        self.assertEqual(got, 0x2A)
        self.assertEqual(yds_db.field_value(record, container.descriptors[1]), 0x1234)
        self.assertAlmostEqual(yds_db.field_value(record, container.descriptors[2]), 1.5)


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


@unittest.skipUnless(_YDS_DB.is_dir(), "YDS installation not present")
class SysSemanticsTests(unittest.TestCase):
    """Cross-reference semantics of the 64-byte Sys records (Phase 27)."""

    @classmethod
    def setUpClass(cls):
        cls.tables = yds_db.load_comm_tables(_YDS_DB)

    def _rows(self, name: str):
        table = yds_db.load_table(_YDS_DB / "Sys" / name)
        rows = [yds_db.decode_sys_record(r, table.container, self.tables) for r in table.records]
        return table, rows

    def test_numeric_row(self):
        _, rows = self._rows("SE0002.dbf")
        row = rows[0]
        self.assertEqual(row["item"], "Engine speed")
        self.assertEqual(row["format"], "%4.0f")
        self.assertEqual(row["unit"], "r/min")
        self.assertEqual(row["reference"], {"table": "SEConv", "id": 0, "formula": "X"})
        self.assertEqual((row["max"], row["min"], row["step"]), (7000.0, 0.0, 1000.0))

    def test_action_row(self):
        _, rows = self._rows("SE0007.dbf")
        row = rows[80]
        self.assertEqual(row["item"], "Ignite ignition coil #1")
        self.assertEqual(row["reference"]["table"], "SEAct")
        self.assertEqual(row["reference"]["id"], 77)

    def test_status_row(self):
        _, rows = self._rows("SE0002.dbf")
        row = rows[24]
        self.assertEqual(row["item"], "Oil press switch")
        self.assertEqual(row["reference"]["table"], "SEBit")
        self.assertEqual(row["reference"]["id"], 0x1006)
        self.assertEqual(row["reference"]["item"], "Shift position switch")

    def test_bit_slots(self):
        _, rows = self._rows("SE0002.dbf")
        row = rows[28]
        self.assertEqual([b["id"] for b in row["bits"]], [4103, 4102, 4101, 4100, 4099, 4098, 4097])
        self.assertEqual([b["slot"] for b in row["bits"]], [7, 6, 4, 3, 2, 1, 0])
        self.assertEqual(row["bits"][0]["item"], "Intake press sensor")

    def test_comm_texts(self):
        self.assertEqual(self.tables.item[1], "Engine speed")
        self.assertEqual(self.tables.unit[2], "r/min")
        self.assertEqual(self.tables.conv[8], "X/10")
        self.assertEqual(self.tables.switch[0x1001], "Normal    Irregular")
        self.assertEqual(self.tables.bit_item[0x1006], "Shift position switch")

    def test_referential_integrity(self):
        counts = collections.Counter()
        for path in sorted((_YDS_DB / "Sys").glob("*.dbf")):
            table = yds_db.load_table(path)
            for record in table.records:
                row = yds_db.decode_sys_record(record, table.container)
                item_id = row["item_id"]
                format_id = row["format_id"]
                unit_id = row["unit_id"]
                conversion_id = row["conversion_id"]
                if item_id != 0xFFFF:
                    counts["item_total"] += 1
                    counts["item_ok"] += item_id in self.tables.item
                if format_id != 0xFFFF:
                    counts["form_total"] += 1
                    counts["form_ok"] += format_id in self.tables.form
                if unit_id != 0xFFFF:
                    counts["unit_total"] += 1
                    counts["unit_ok"] += unit_id in self.tables.unit
                if conversion_id != 0xFFFF:
                    if format_id != 0xFFFF:
                        counts["numeric_total"] += 1
                        counts["numeric_ok"] += conversion_id in self.tables.conv
                    elif conversion_id >= 0x1000:
                        counts["status_total"] += 1
                        counts["status_ok"] += conversion_id in self.tables.bit
                    else:
                        counts["action_total"] += 1
                        counts["action_ok"] += conversion_id in self.tables.act
        self.assertEqual(counts["item_ok"], counts["item_total"])
        self.assertEqual(counts["form_ok"], counts["form_total"])
        self.assertEqual(counts["unit_ok"], counts["unit_total"])
        self.assertEqual(counts["status_ok"], counts["status_total"])
        self.assertEqual(counts["action_ok"], counts["action_total"])
        self.assertGreaterEqual(counts["numeric_ok"] / counts["numeric_total"], 0.99)
        # Corpus totals for the shipped YDS 1.33 database.
        self.assertEqual(counts["item_total"], 2106)
        self.assertEqual(counts["form_total"], 1346)
        self.assertEqual(counts["unit_total"], 1504)
        self.assertEqual(counts["action_total"], 829)
        self.assertEqual(counts["status_total"], 157)
        self.assertEqual(counts["numeric_total"], 1346)


if __name__ == "__main__":
    unittest.main()
