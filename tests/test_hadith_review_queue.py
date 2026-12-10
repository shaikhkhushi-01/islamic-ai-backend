import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class HadithReviewQueueTests(unittest.TestCase):
    def test_pilot_case_is_metadata_only_and_blocked(self):
        queue = json.loads((ROOT / "data/hadith_review_queue.json").read_text(encoding="utf-8"))
        self.assertEqual(len(queue), 1)
        case = queue[0]
        self.assertEqual(case["review_id"], "hadith-human-001")
        self.assertEqual(case["source_entry_id"], "4560")
        self.assertEqual(case["human_review_status"], "awaiting_human_review")
        self.assertEqual(case["translation_version"], "not_captured")
        self.assertTrue(case["do_not_publish"])
        self.assertTrue(case["do_not_import_to_production"])
        self.assertIsNone(case["verdict"])
        self.assertEqual(case["reviewers"], [])

if __name__ == "__main__":
    unittest.main()
