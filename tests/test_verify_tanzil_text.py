import tempfile
import unittest
from pathlib import Path
from scripts.verify_tanzil_text import verify

class VerifyTanzilTextTests(unittest.TestCase):
    def test_incomplete_corpus_fails_full_corpus_gate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"tiny.txt"
            p.write_text("1|1|بِسْمِ اللَّهِ\\n", encoding="utf-8")
            result=verify(p)
            self.assertEqual(result["status"], "FAIL")
            self.assertTrue(any("sequence" in e for e in result["errors"]))
    def test_malformed_record_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.txt"
            p.write_text("not-a-record\\n", encoding="utf-8")
            result=verify(p)
            self.assertEqual(result["status"], "FAIL")
            self.assertTrue(any("malformed" in e for e in result["errors"]))
    def test_duplicate_locator_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"dup.txt"
            p.write_text("1|1|بِسْمِ اللَّهِ\\n1|1|الْحَمْدُ لِلَّهِ\\n", encoding="utf-8")
            result=verify(p)
            self.assertTrue(any("duplicate" in e for e in result["errors"]))

if __name__=="__main__":
    unittest.main()
