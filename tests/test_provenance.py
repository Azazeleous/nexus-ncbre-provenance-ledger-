import tempfile
import unittest
from pathlib import Path

from nexus_ncbre.model_profile import ModelProfile
from nexus_ncbre.provenance import AppendOnlyLedger


class ProvenanceTests(unittest.TestCase):
    def test_append_verify_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            ledger = AppendOnlyLedger(path)
            ledger.append("job.started", {"job_id": "one"})
            ledger.append("job.completed", {"hashes": 9})
            self.assertEqual(ledger.verify()[0:2], (True, 2))
            path.write_text(path.read_text().replace('"hashes":9', '"hashes":8'))
            self.assertFalse(ledger.verify()[0])

    def test_profile_arithmetic(self):
        p = ModelProfile("NCBRE_MODEL_PROFILE_V1", 1_000_000_000, 50_000, 4096, True).receipt()
        self.assertEqual(p["embedding_params"], 204_800_000)
        self.assertEqual(p["non_embedding_params"], 795_200_000)
        self.assertEqual(len(p["profile_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
