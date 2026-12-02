import unittest
from yefl.crypto_analysis import xor_single_byte, rc4, tea_decrypt_block, try_transformations


class TestCryptoAnalysis(unittest.TestCase):
    def test_xor_single_byte_returns_list(self):
        r = xor_single_byte(b"AAAA")
        self.assertIsInstance(r, list)
        self.assertGreater(len(r), 0)
        self.assertIn("key", r[0])

    def test_xor_single_byte_prefers_correct_key(self):
        data = bytes(b ^ 0x42 for b in b"Hello World!!")
        r = xor_single_byte(data)
        self.assertIn(0x42, [x["key"] for x in r[:5]])

    def test_rc4_roundtrip(self):
        key = b"secret"
        msg = b"hello"
        ct = rc4(msg, key)
        pt = rc4(ct, key)
        self.assertEqual(pt, msg)

    def test_tea_block_length(self):
        self.assertEqual(tea_decrypt_block(b"\x00" * 7, b"\x00" * 16), b"")
        self.assertEqual(len(tea_decrypt_block(b"\x00" * 8, b"\x00" * 16)), 8)

    def test_try_transformations(self):
        r = try_transformations(bytes(range(256)))
        self.assertIsInstance(r, list)
        names = [x["name"] for x in r]
        self.assertIn("invert", names)


if __name__ == "__main__":
    unittest.main()