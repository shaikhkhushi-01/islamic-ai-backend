import unittest
from unittest.mock import patch

import hadith_engine
import quran_engine
from services.text_matching import normalize_text, tokenize, relevance_score
from services.retrieval_service import retrieve_context
from services.search_service import find_best_match
from rag_engine import split_into_chunks, calculate_score


class TextMatchingTests(unittest.TestCase):
    def test_normalization_keeps_letter_s(self):
        self.assertEqual(normalize_text("Salah, fasting & charity!"), "salah fasting charity")

    def test_islamic_aliases_normalize(self):
        self.assertIn("prayer", tokenize("Namaz and Salah"))
        self.assertIn("fasting", tokenize("Roza / Sawm"))
        self.assertIn("charity", tokenize("Sadaqah"))

    def test_relevance_requires_shared_evidence(self):
        score, coverage = relevance_score("importance of fasting", "Fasting in Ramadan builds patience")
        self.assertGreaterEqual(score, 38)
        self.assertGreaterEqual(coverage, 0.34)

        unrelated, unrelated_coverage = relevance_score("importance of fasting", "Hijab and depression")
        self.assertEqual(unrelated_coverage, 0)
        self.assertEqual(unrelated, 0)

    def test_calculate_score_rejects_zero_overlap(self):
        self.assertEqual(calculate_score("fasting", "hijab depression"), 0)

    def test_unknown_topic_does_not_fall_back_to_unrelated_topic(self):
        self.assertIsNone(
            find_best_match("Explain the Hadith about intentions", ["charity", "prayer", "fasting"])
        )


class ScriptureRetrievalTests(unittest.TestCase):
    def test_long_fasting_question_retrieves_taqwa_verse(self):
        results = quran_engine.search_quran(
            "Explain the purpose of fasting in Islam using Quran references. "
            "Include surah and ayah numbers, and do not invent quotations."
        )
        self.assertTrue(results)
        self.assertTrue(any(item.get("reference") == "Qur'an 2:183" for item in results))

    def test_intentions_query_does_not_return_unrelated_hadith(self):
        results = hadith_engine.search_hadith(
            "Explain the Hadith about intentions. Give its collection and reference number."
        )
        self.assertEqual(results, [])


class ChunkingTests(unittest.TestCase):
    def test_chunks_preserve_paragraphs_when_possible(self):
        chunks = split_into_chunks("First paragraph.\n\nSecond paragraph.")
        self.assertEqual(len(chunks), 1)
        self.assertIn("Second paragraph.", chunks[0])

    def test_long_text_is_bounded(self):
        chunks = split_into_chunks("x" * 1500, chunk_size=700)
        self.assertEqual([len(chunk) for chunk in chunks], [700, 700, 100])


class RetrievalIsolationTests(unittest.TestCase):
    @patch("services.retrieval_service.semantic_search")
    @patch("services.retrieval_service.search_database")
    def test_direct_topic_context_prevents_semantic_mixing(self, search, semantic):
        strong_context = (
            "Fasting in Ramadan is prescribed to develop taqwa and patience. "
            "The Qur'an explains this purpose in Qur'an 2:183."
        )
        search.return_value = {"topic": "Fasting", "text": strong_context, "related": []}
        result = retrieve_context("What is fasting?", "session-1")
        self.assertEqual(result["context"], strong_context)
        semantic.assert_not_called()

    @patch("services.retrieval_service.semantic_search")
    @patch("services.retrieval_service.search_database")
    def test_semantic_fallback_replaces_weak_direct_context(self, search, semantic):
        search.return_value = {"topic": "Fasting", "text": "Fasting context", "related": []}
        semantic.return_value = [
            {"topic": "Fasting", "text": "Fasting in Ramadan develops taqwa and patience according to Qur'an 2:183.", "reference": "Qur'an 2:183"}
        ]
        result = retrieve_context("What is the purpose of fasting in Ramadan?", "session-1")
        self.assertIn("develops taqwa and patience", result["context"])
        semantic.assert_called_once()

    @patch("services.retrieval_service.semantic_search")
    @patch("services.retrieval_service.search_database")
    def test_semantic_fallback_only_when_direct_context_missing(self, search, semantic):
        search.return_value = {"topic": None, "text": "", "related": []}
        semantic.return_value = [
            {"topic": "Fasting", "text": "Fasting teaches patience", "reference": "KB-1"}
        ]
        result = retrieve_context("What is fasting?", "session-1")
        self.assertIn("Fasting teaches patience", result["context"])
        self.assertIn("KB-1", result["context"])


if __name__ == "__main__":
    unittest.main()
