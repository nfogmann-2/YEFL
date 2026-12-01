from __future__ import annotations

import unittest

from yefl.binary import (
    byte_histogram,
    compare_bytes,
    detect_vector_table,
    entropy,
    find_ascii_strings,
    find_utf16le_strings,
    hexdump,
    longest_run,
    repeated_quadgrams,
)


class BinaryTests(unittest.TestCase):
    def test_entropy_known_values(self) -> None:
        self.assertEqual(entropy(b""), 0.0)
        self.assertEqual(entropy(b"\x00" * 1024), 0.0)
        self.assertAlmostEqual(entropy(bytes(range(256))), 8.0, places=6)

    def test_histogram(self) -> None:
        histogram = byte_histogram(b"AAB", 2)
        self.assertEqual(histogram[0]["byte"], "0x41")
        self.assertEqual(histogram[0]["count"], 2)

    def test_hexdump_offsets(self) -> None:
        lines = hexdump(b"AB", base_offset=0x10)
        self.assertIn("00000010", lines[0])
        self.assertIn("41 42", lines[0])

    def test_strings_include_raw_offsets(self) -> None:
        data = b"---HELLO_WORLD---\x00\x00" + "ABCDEF".encode("utf-16-le")
        ascii_hits = find_ascii_strings(data)
        utf_hits = find_utf16le_strings(data)
        self.assertEqual(ascii_hits[0]["text"], "---HELLO_WORLD---")
        self.assertEqual(ascii_hits[0]["file_offset"], 0)
        self.assertEqual(utf_hits[0]["text"], "ABCDEF")

    def test_compare_bytes(self) -> None:
        identical = compare_bytes(b"ABCD", b"ABCD")
        self.assertTrue(identical["identical"])
        changed = compare_bytes(b"ABCD", b"ABXD")
        self.assertEqual(changed["first_difference"], 2)
        self.assertEqual(changed["differing_bytes_in_common_range"], 1)
        self.assertEqual(changed["changed_regions"], [{"start": 2, "end": 3}])
        length_change = compare_bytes(b"AB", b"ABCD")
        self.assertFalse(length_change["identical"])
        self.assertAlmostEqual(length_change["similarity_over_longest"], 0.5)

    def test_repeated_quadgrams(self) -> None:
        data = b"\x16\x8B\x45\xA2" * 12
        top = repeated_quadgrams(data, top=1)
        self.assertEqual(top[0]["hex"], "168B45A2")
        self.assertEqual(top[0]["count"], 12)

    def test_longest_run(self) -> None:
        self.assertEqual(longest_run(b"AAABBBB", value=0x42), {"value": "0x42", "length": 4, "start": 3})

    def test_vector_table_decodes_without_mapping(self) -> None:
        data = (0xFF000080).to_bytes(4, "big") + b"\xFF" * 12
        table = detect_vector_table(data, endian="big", width=4,
                                    plausible_ranges=[(0xFF000000, 0xFF000100)])
        self.assertEqual(table["entries"][0]["decoded_value"], "0xFF000080")
        self.assertTrue(table["entries"][0]["plausible"])
        self.assertEqual(table["classification"], "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
