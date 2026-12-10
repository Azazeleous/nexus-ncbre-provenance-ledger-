import unittest

from nexus_ncbre.bitcoin import (
    BitcoinError,
    Header,
    compact_to_target,
    search_nonce_range,
    sha256d,
    target_to_compact,
)


class BitcoinTests(unittest.TestCase):
    def test_sha256d_empty(self):
        self.assertEqual(
            sha256d(b"").hex(),
            "5df6e0e2761359d30a8275058e299fcc0381534545f55cf43e41983f5d4c9456",
        )

    def test_compact_round_trip(self):
        bits = 0x1D00FFFF
        self.assertEqual(target_to_compact(compact_to_target(bits)), bits)

    def test_genesis_header(self):
        raw = bytes.fromhex(
            "01000000"
            + "00" * 32
            + "3ba3edfd7a7b12b27ac72c3e67768f617fc81bc3888a51323a9fb8aa4b1e5e4a"
            + "29ab5f49"
            + "ffff001d"
            + "1dac2b7c"
        )
        header = Header(raw)
        self.assertEqual(header.nonce, 2083236893)
        self.assertEqual(
            header.displayed_hash,
            "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f",
        )
        self.assertTrue(header.verify_pow())

    def test_header_length(self):
        with self.assertRaises(BitcoinError):
            Header(b"short")

    def test_search_exact_range(self):
        result = search_nonce_range(bytes(76), 7, 10, 1)
        self.assertIsNone(result.nonce)
        self.assertEqual(result.hashes_checked, 3)

    def test_range_rejects_overflow(self):
        with self.assertRaises(BitcoinError):
            search_nonce_range(bytes(76), 0, (1 << 32) + 1, 1)


if __name__ == "__main__":
    unittest.main()
