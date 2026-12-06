import unittest

from services.text_matching import normalize_text, tokenize


class MultilingualNormalizationTests(unittest.TestCase):
    def test_arabic_diacritics_and_alef_variants_normalize(self):
        self.assertEqual(normalize_text("إِيمَان"), "ايمان")
        self.assertEqual(normalize_text("ٱلْقُرْآن"), "القران")

    def test_arabic_and_urdu_topic_terms_map_to_shared_concepts(self):
        cases = {
            "صبر": "patience",
            "شُكْر": "gratitude",
            "رحمة": "mercy",
            "صدقہ": "charity",
            "علم": "knowledge",
            "عدل": "justice",
            "والدین": "parents",
            "نماز": "prayer",
            "روزہ": "fasting",
            "دعا": "supplication",
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertIn(expected, tokenize(source))

    def test_english_aliases_remain_unchanged(self):
        self.assertIn("patience", tokenize("sabr"))
        self.assertIn("gratitude", tokenize("shukr"))


if __name__ == "__main__":
    unittest.main()
