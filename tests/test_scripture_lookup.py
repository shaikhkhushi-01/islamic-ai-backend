import unittest
from unittest.mock import patch

import hadith_engine
import quran_engine


class ScriptureLookupTests(unittest.TestCase):
    def test_quran_returns_source_metadata_for_relevant_query(self):
        results = quran_engine.search_quran("patience")
        self.assertTrue(results)
        self.assertEqual(results[0]["reference"], "Qur'an 2:153")
        self.assertTrue(results[0]["source_url"].startswith("https://"))
        self.assertIn("translation_attribution", results[0])

    def test_quran_rejects_unrelated_query(self):
        self.assertEqual(quran_engine.search_quran("quantum spacecraft"), [])

    def test_hadith_results_are_explicitly_paraphrased(self):
        results = hadith_engine.search_hadith("kindness")
        self.assertTrue(results)
        self.assertEqual(results[0]["reference"], "Sahih Muslim 2593")
        self.assertEqual(results[0]["text_type"], "paraphrase")
        self.assertIn("not a direct quotation", results[0]["wording_status"].lower())

    def test_hadith_rejects_unrelated_query(self):
        self.assertEqual(hadith_engine.search_hadith("volcano spacecraft"), [])

    def test_empty_queries_return_no_results(self):
        self.assertEqual(quran_engine.search_quran(" "), [])
        self.assertEqual(hadith_engine.search_hadith(None), [])

    def test_ranked_search_respects_limit(self):
        with patch.object(quran_engine, "quran", [
            {"surah":"A", "ayah":1, "topic":"patience", "text":"patient"},
            {"surah":"B", "ayah":2, "topic":"patience", "text":"patient"},
        ]):
            self.assertEqual(len(quran_engine.search_quran("patience", limit=1)), 1)


if __name__ == "__main__":
    unittest.main()
