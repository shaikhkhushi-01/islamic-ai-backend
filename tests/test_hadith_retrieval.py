"""Regression tests for natural-language Hadith retrieval."""
import unittest

from hadith_engine import search_hadith


class HadithRetrievalTests(unittest.TestCase):
    def test_natural_language_parents_kindness_question(self):
        results = search_hadith(
            "What did Prophet Muhammad teach about treating parents with kindness?"
        )
        self.assertTrue(results, "Expected the parents Hadith to be retrieved")
        parents = [item for item in results if item.get("reference") == "Sahih al-Bukhari 5970"]
        self.assertTrue(parents, f"Expected Sahih al-Bukhari 5970; got {[r.get('reference') for r in results]}")
        record = parents[0]
        self.assertEqual(record.get("text_type"), "paraphrase")
        self.assertIn("not a direct quotation", record.get("wording_status", "").lower())
        self.assertEqual(record.get("source_url"), "https://sunnah.com/bukhari:5970")

    def test_unrelated_question_still_abstains(self):
        self.assertEqual(search_hadith("quantum spacecraft volcano"), [])


if __name__ == "__main__":
    unittest.main()
