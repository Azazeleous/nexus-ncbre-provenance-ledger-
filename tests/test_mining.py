import tempfile
import unittest
from pathlib import Path

from nexus_ncbre.bitcoin import search_nonce_stride, sha256d, sha256d_from_prefix_midstate
from nexus_ncbre.mining import NCSVJobMetadata, allocate_stride_lanes, run_stride_lane
from nexus_ncbre.model_profile import ModelProfile
from nexus_ncbre.provenance import AppendOnlyLedger


class NCSVStrideTests(unittest.TestCase):
    def test_midstate_digest_matches_reference_sha256d(self):
        prefix = bytes(range(76))
        for nonce in (0, 1, 0xFFFFFFFF):
            header = prefix + nonce.to_bytes(4, "little")
            self.assertEqual(sha256d_from_prefix_midstate(prefix, nonce), sha256d(header))

    def test_stride_lanes_partition_interval_without_overlap(self):
        lanes = allocate_stride_lanes("job-1", 5, 22, 4)
        candidates = []
        for lane in lanes:
            candidates.extend(range(lane.next_nonce, lane.end_nonce_exclusive, lane.lane_count))
        self.assertEqual(sorted(candidates), list(range(5, 22)))
        self.assertEqual(len(candidates), len(set(candidates)))

    def test_stride_checkpoint_resumes_at_next_candidate(self):
        first = search_nonce_stride(bytes(76), 0, 10, 0, 4, 1)
        self.assertIsNone(first.nonce)
        self.assertEqual(first.hashes_checked, 3)
        self.assertEqual(first.next_nonce, 12)
        resumed = search_nonce_stride(bytes(76), 0, 10, 0, 4, 1, next_nonce=first.next_nonce)
        self.assertEqual(resumed.hashes_checked, 0)
        self.assertEqual(resumed.next_nonce, 12)

    def test_invalid_network_is_rejected(self):
        with self.assertRaises(ValueError):
            NCSVJobMetadata("job-3", "aabb", "window-8", network="production")

    def test_extranonce_is_provenance_not_bitcoin_nonce(self):
        metadata = NCSVJobMetadata("job-2", "aabbcc", "window-7", "external-extranonce-context", "main", "template-42")
        lane = allocate_stride_lanes("job-2", 0, 4, 2)[1]
        profile = ModelProfile("NCBRE_MODEL_PROFILE_V1", 100, 1, 1, True)
        with tempfile.TemporaryDirectory() as tmp:
            ledger = AppendOnlyLedger(Path(tmp) / "ledger.jsonl")
            receipt = run_stride_lane(bytes(76), (1 << 256) - 1, metadata, lane, profile, ledger)
            self.assertEqual(receipt["payload"]["candidate_nonce"], 1)
            self.assertEqual(receipt["payload"]["network"], "main")
            self.assertEqual(receipt["payload"]["template_id"], "template-42")
            self.assertEqual(receipt["payload"]["candidate_header_hex"], (bytes(76) + (1).to_bytes(4, "little")).hex())
            self.assertTrue(receipt["payload"]["candidate_verified"])
            self.assertEqual(
                receipt["payload"]["job_metadata"]["extranonce_context"],
                "external-extranonce-context",
            )
            self.assertEqual(receipt["payload"]["lane"]["next_nonce"], 3)
            self.assertTrue(ledger.verify()[0])


if __name__ == "__main__":
    unittest.main()
