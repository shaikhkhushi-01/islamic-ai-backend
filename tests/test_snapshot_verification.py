import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.verify_corpus_snapshot import verify_snapshot


class SnapshotVerificationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.artifact = self.root / "snapshot.txt"
        self.manifest = self.root / "manifest.json"
        self.registry = self.root / "registry.json"
        self.raw = "بِسْمِ اللَّهِ".encode("utf-8")
        self.artifact.write_bytes(self.raw)
        self.registry.write_text(json.dumps({"sources": [{
            "source_id": "test-source",
            "source_url": "https://example.org/source",
            "rights_status": "restricted",
            "license_url": "https://example.org/license",
            "required_attribution": "Test source attribution"
        }]}), encoding="utf-8")
        self.data = {
            "source_id": "test-source",
            "source_url": "https://example.org/source",
            "source_version": "1.0",
            "language": "ar",
            "acquired_at": "2026-12-10T10:00:00Z",
            "sha256": hashlib.sha256(self.raw).hexdigest(),
            "attribution": "Test source attribution",
            "terms_evidence": "https://example.org/license",
            "reviewed_by": "test reviewer",
            "rights_decision": "restricted_exact_use",
            "transformed": False,
            "snapshot_id": "test-001"
        }

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self):
        self.manifest.write_text(json.dumps(self.data), encoding="utf-8")
        return verify_snapshot(self.artifact, self.manifest, self.registry)

    def test_exact_snapshot_passes_review_gate(self):
        self.assertEqual(self.run_check()["status"], "APPROVED_FOR_REVIEW")

    def test_hash_mismatch_is_quarantined(self):
        self.data["sha256"] = "0" * 64
        self.assertEqual(self.run_check()["status"], "QUARANTINED")

    def test_permission_required_source_is_quarantined(self):
        registry = json.loads(self.registry.read_text(encoding="utf-8"))
        registry["sources"][0]["rights_status"] = "permission_required"
        self.registry.write_text(json.dumps(registry), encoding="utf-8")
        self.assertEqual(self.run_check()["status"], "QUARANTINED")

    def test_arabic_language_without_arabic_characters_is_quarantined(self):
        self.artifact.write_text("English only", encoding="utf-8")
        self.data["sha256"] = hashlib.sha256(self.artifact.read_bytes()).hexdigest()
        self.assertEqual(self.run_check()["status"], "QUARANTINED")

    def test_transformed_canonical_artifact_is_quarantined(self):
        self.data["transformed"] = True
        self.assertEqual(self.run_check()["status"], "QUARANTINED")


if __name__ == "__main__":
    unittest.main()
