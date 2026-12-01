from __future__ import annotations

import unittest

from yefl.formats import FormatError, detect_format, flatten_image, parse_intel_hex, parse_srec


class IntelHexTests(unittest.TestCase):
    def test_parse_extended_linear_address(self) -> None:
        text = "\n".join([
            ":020000040010EA",
            ":0400000001020304F2",
            ":00000001FF",
        ])
        image = parse_intel_hex(text)
        self.assertEqual(image.fmt, "INTEL_HEX")
        self.assertEqual(image.segments[0].address, 0x00100000)
        self.assertEqual(image.segments[0].data, bytes([1, 2, 3, 4]))
        base, data = flatten_image(image)
        self.assertEqual(base, 0x00100000)
        self.assertEqual(data, bytes([1, 2, 3, 4]))

    def test_reject_bad_checksum(self) -> None:
        with self.assertRaises(FormatError):
            parse_intel_hex(":040000000102030400")


class SRecordTests(unittest.TestCase):
    def test_parse_s1_and_entrypoint(self) -> None:
        text = "\n".join([
            "S00600004844521B",
            "S107010041424344ED",
            "S9030100FB",
        ])
        image = parse_srec(text)
        self.assertEqual(image.segments[0].address, 0x0100)
        self.assertEqual(image.segments[0].data, b"ABCD")
        self.assertEqual(image.entrypoint, 0x0100)
        self.assertEqual(image.metadata["header"], "HDR")

    def test_reject_bad_checksum(self) -> None:
        with self.assertRaises(FormatError):
            parse_srec("S10701004142434400")


class DetectionTests(unittest.TestCase):
    def test_detect_formats(self) -> None:
        self.assertEqual(detect_format(b":01000000FF00\n", "x.hex"), "INTEL_HEX")
        self.assertEqual(detect_format(b"S1070100AABBCCDDEE\n", "x.srec"), "SRECORD")
        self.assertEqual(detect_format(b"\x00\x01\x02", "x.bin"), "BIN")
        self.assertEqual(detect_format(b"\x00\x01\x02", "x.mpc"), "BIN")


if __name__ == "__main__":
    unittest.main()
