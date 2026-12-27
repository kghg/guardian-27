"""Synthetic negative cases. No external lists, packages or restored models needed."""
import hashlib
from pathlib import Path
import tempfile
import unittest

import check_rights_evidence as audit


class EvidenceTests(unittest.TestCase):
    def test_wrong_hash_stops_before_parse(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample"
            path.write_bytes(b"\xff")
            with self.assertRaisesRegex(ValueError, "input hash mismatch"):
                audit.names(path, "0" * 64)

    def test_changed_model_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample"
            path.write_bytes(b"synthetic")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            audit.verify(path, digest)
            path.write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                audit.verify(path, digest)

    def test_suffix_direction(self):
        root = {"example.invalid"}
        child = {"child.example.invalid"}
        self.assertTrue(audit.covered("child.example.invalid", root))
        self.assertFalse(audit.covered("example.invalid", child))
        self.assertFalse(audit.covered("otherexample.invalid", root))


if __name__ == "__main__":
    unittest.main()
