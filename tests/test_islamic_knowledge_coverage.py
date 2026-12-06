"""Regression coverage for natural-language Islamic knowledge lookups.

These are deterministic retrieval tests, not a claim that the curated corpus is
complete or that summaries replace scholarly review.
"""
import unittest

import quran_engine
from services.text_matching import normalize_text, tokenize


class IslamicKnowledgeCoverageTests(unittest.TestCase):
    def test_quran_spelling_normalization(self):
        self.assertEqual(normalize_text("Qur'an"), "quran")
        self.assertEqual(normalize_text("Qur’an"), "quran")
        self.assertEqual(normalize_text("Quran"), "quran")

    def test_natural_language_questions_retrieve_relevant_verses(self):
        cases = {
            "What does the Quran say about patience?": "patience",
            "What does the Qur'an teach about gratitude?": "gratitude",
            "Tell me about mercy and forgiveness in the Quran": "forgiveness",
            "What does Islam say about treating parents?": "parents",
            "What does Islam teach about kindness towards parents?": "parents",
            "What does the Quran say about justice?": "justice",
            "What does the Quran teach about justice and treating people fairly?": "justice",
            "How should Muslims treat others fairly?": "justice",
            "What are the Quran's teachings about charity?": "charity",
            "What does the Quran teach about charity and helping the poor?": "charity",
            "How should Muslims help people in need?": "charity",
            "What does the Quran say about zakat recipients?": "charity",
            "Why do Muslims fast in Ramadan?": "fasting",
            "What does the Quran say about seeking knowledge?": "knowledge",
            "How should believers deal with hardship?": "hardship",
            "What does the Quran say about trusting Allah?": "trust",
        }
        for question, topic in cases.items():
            with self.subTest(question=question):
                results = quran_engine.search_quran(question)
                self.assertTrue(results, f"No Quran result for: {question}")
                self.assertTrue(
                    any(item.get("topic") == topic for item in results),
                    f"Expected topic {topic!r} for: {question}; got "
                    f"{[item.get('topic') for item in results]}",
                )

    def test_justice_question_returns_relevant_verses(self):
        results = quran_engine.search_quran(
            "What does the Quran teach about justice and treating people fairly?", limit=5
        )
        references = {item["reference"] for item in results}
        self.assertTrue(
            references.intersection({"Qur'an 16:90", "Qur'an 4:135", "Qur'an 5:8"}),
            f"Expected justice references; got {references}",
        )

    def test_charity_question_returns_poor_and_needy_references(self):
        results = quran_engine.search_quran(
            "What does the Quran teach about charity and helping the poor?", limit=5
        )
        references = {item["reference"] for item in results}
        self.assertTrue(
            references.intersection({"Qur'an 9:60", "Qur'an 76:8", "Qur'an 2:215"}),
            f"Expected poor/needy charity references; got {references}",
        )

    def test_patience_question_returns_multiple_relevant_references(self):
        results = quran_engine.search_quran(
            "What does the Quran say about patience?", limit=5
        )
        references = {item["reference"] for item in results}
        self.assertIn("Qur'an 2:153", references)
        self.assertTrue(
            references.intersection({
                "Qur'an 2:155", "Qur'an 2:156", "Qur'an 2:157",
                "Qur'an 3:200", "Qur'an 39:10",
            })
        )

    def test_every_quran_record_has_traceable_provenance(self):
        for record in quran_engine.quran:
            with self.subTest(reference=record.get("reference")):
                self.assertTrue(record.get("reference"))
                self.assertTrue(record.get("source_url", "").startswith("https://"))
                self.assertIn(record.get("text_type"), {"paraphrase", "excerpt_or_paraphrase"})
                self.assertTrue(record.get("translation_attribution"))

    def test_unrelated_query_still_abstains(self):
        self.assertEqual(quran_engine.search_quran("quantum spacecraft volcano"), [])

    def test_empty_query_still_abstains(self):
        self.assertEqual(quran_engine.search_quran("  "), [])
        self.assertEqual(quran_engine.search_quran(None), [])


if __name__ == "__main__":
    unittest.main()
