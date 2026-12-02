"""Deterministic unit tests for the lightweight lexical/fuzzy retriever."""
import unittest

from rag_engine import calculate_score, get_words, normalize_text


class RetrievalHelpersTest(unittest.TestCase):
    def test_normalize_text_removes_punctuation_and_collapses_space(self):
        self.assertEqual(normalize_text("  Salah,  Prayer! "), "salah prayer")

    def test_get_words_returns_unique_tokens(self):
        self.assertEqual(get_words("prayer prayer salah"), {"prayer", "salah"})

    def test_identical_query_and_candidate_score_high(self):
        score = calculate_score("daily prayer", "daily prayer")
        self.assertGreaterEqual(score, 99.0)

    def test_empty_query_has_zero_score(self):
        self.assertEqual(calculate_score("", "daily prayer"), 0)


if __name__ == "__main__":
    unittest.main()
