import hashlib
import math
import unittest

from yefl.auxiliary import entropy, sliding_entropy, compare, boundary_analysis, correlate, compression_scan


class TestAuxiliary(unittest.TestCase):
    def test_entropy_empty(self):
        self.assertEqual(entropy(b""), 0.0)

    def test_entropy_uniform(self):
        self.assertAlmostEqual(entropy(bytes([0] * 100)), 0.0)

    def test_entropy_maxish(self):
        data = bytes(range(256)) * 4
        self.assertGreater(entropy(data), 7.9)

    def test_sliding_entropy(self):
        data = bytes(range(256)) * 4
        r = sliding_entropy(data, window=256, step=256)
        self.assertGreater(len(r), 0)
        self.assertIn("offset", r[0])
        self.assertIn("entropy", r[0])

    def test_compare_identical(self):
        data = bytes([1, 2, 3, 4])
        r = compare(data, data)
        self.assertEqual(r["identical_bytes"], 4)
        self.assertEqual(r["differing_bytes"], 0)
        self.assertEqual(len(r["diff_runs"]), 0)

    def test_compare_all_diff(self):
        a = bytes([0, 0, 0, 0])
        b = bytes([1, 1, 1, 1])
        r = compare(a, b)
        self.assertEqual(r["identical_bytes"], 0)
        self.assertEqual(r["differing_bytes"], 4)

    def test_compare_runs(self):
        a = bytes([1, 1, 2, 2])
        b = bytes([1, 9, 2, 2])
        r = compare(a, b)
        self.assertEqual(r["identical_bytes"], 3)
        self.assertEqual(len(r["diff_runs"]), 1)

    def test_boundary_analysis(self):
        data = bytes([0] * 0x14040)
        r = boundary_analysis(data)
        self.assertEqual(r["size"], 0x14040)
        self.assertEqual(r["excess_over_0x14000"], 0x40)

    def test_correlate_found(self):
        fw = b"\x00" * 10 + b"HELLOWORLD123456" + b"\x00" * 10
        aux = b"XX" + b"HELLOWORLD123456" + b"YY"
        r = correlate(fw, aux, min_len=8)
        self.assertGreater(len(r), 0)
        self.assertEqual(r[0]["fw_offset"], 10)

    def test_correlate_none(self):
        fw = bytes([0] * 100)
        aux = bytes([1] * 100)
        r = correlate(fw, aux, min_len=8)
        self.assertEqual(r, [])

    def test_compression_scan_empty(self):
        self.assertEqual(compression_scan(b"\x00" * 100), [])

    def test_compression_scan_finds(self):
        data = b"\x00" * 10 + b"\x78\x9c" + b"\x00" * 10
        r = compression_scan(data)
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]["offset"], 10)

    def test_verify_matching_bytes(self):
        from yefl.auxiliary import verify
        import tempfile, os
        a = bytes(range(256)) * 4
        b = bytearray(a); b[5] = 99
        pa = os.path.join(tempfile.gettempdir(), "a.bin")
        pb = os.path.join(tempfile.gettempdir(), "b.bin")
        open(pa, "wb").write(a); open(pb, "wb").write(b)
        r = verify(pa, pb)
        self.assertEqual(r["matching_bytes"], len(a) - 1)
        self.assertFalse(r["hashes_equal"])

    def test_statistics(self):
        from yefl.auxiliary import statistics
        r = statistics(bytes([0] * 100))
        self.assertEqual(r["unique_bytes"], 1)
        self.assertEqual(r["entropy"], 0.0)

    def test_compare_series_stable(self):
        from yefl.auxiliary import compare_series
        data = bytes([1, 2, 3, 4])
        acqs = [{"path": "a", "sha256": "x", "data": data},
                {"path": "b", "sha256": "y", "data": data}]
        r = compare_series(acqs, block_size=2)
        self.assertEqual(r["acquisition_count"], 2)
        self.assertEqual(r["offset_counts"].get("CHANGES_BETWEEN_READS", 0), 0)
        self.assertTrue(all(b["stable"] for b in r["blocks"]))

    def test_compare_series_changes(self):
        from yefl.auxiliary import compare_series
        a = bytes([1, 2, 3, 4])
        b = bytes([1, 9, 3, 4])
        acqs = [{"path": "a", "sha256": "x", "data": a},
                {"path": "b", "sha256": "y", "data": b}]
        r = compare_series(acqs, block_size=4)
        self.assertEqual(r["offset_counts"].get("CHANGES_BETWEEN_READS", 0), 1)

    def test_region_history(self):
        from yefl.auxiliary import region_history
        data = bytes([1, 2, 3, 4])
        acqs = [{"path": "a", "sha256": "x", "data": data},
                {"path": "b", "sha256": "y", "data": data}]
        r = region_history(acqs, 0, 3)
        self.assertTrue(r["stable_across_all"])
        self.assertEqual(len(r["acquisitions"]), 2)


if __name__ == "__main__":
    unittest.main()