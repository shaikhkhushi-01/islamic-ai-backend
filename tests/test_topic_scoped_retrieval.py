import unittest
from unittest.mock import patch

from services import retrieval_service
import quran_engine


class TopicScopedRetrievalTests(unittest.TestCase):
    @patch("services.retrieval_service.search_database")
    @patch("services.retrieval_service.semantic_search")
    @patch("services.context_service.has_enough_context", return_value=False)
    def test_hadith_intentions_does_not_fall_back_to_charity(
        self, _enough, semantic_search, search_database
    ):
        search_database.return_value = {
            "text": "Charity is an important act of worship.",
            "topic": "charity",
            "references": [{"label": "Qur'an 2:261", "type": "knowledge"}],
            "reference": "Qur'an 2:261",
        }
        result = retrieval_service.retrieve_context(
            "Explain the Hadith about intentions", "test-user"
        )
        semantic_search.assert_not_called()
        self.assertEqual(result["context"], "")
        self.assertEqual(result["references"], [])
        self.assertIsNone(result["topic"])

    @patch("services.retrieval_service.search_database")
    @patch("services.retrieval_service.semantic_search")
    @patch("services.context_service.has_enough_context", side_effect=lambda value: bool(value and len(value) > 20))
    def test_prayer_fallback_keeps_only_prayer_topic(
        self, _enough, semantic_search, search_database
    ):
        search_database.return_value = {"text": "", "references": [], "reference": ""}
        semantic_search.return_value = [
            {"topic": "prayer", "text": "Prayer is prescribed at appointed times.", "reference": "Qur'an 4:103"},
            {"topic": "charity", "text": "Charity supports people in need.", "reference": "Qur'an 2:261"},
        ]
        result = retrieval_service.retrieve_context(
            "What does the Quran say about Salah?", "test-user"
        )
        self.assertIn("Topic: prayer", result["context"])
        self.assertNotIn("Topic: charity", result["context"])
        self.assertEqual(
            result["references"],
            [{"label": "Qur'an 4:103", "type": "knowledge"}],
        )

    @patch.object(quran_engine, "relevance_score", return_value=(90, 1.0))
    def test_salah_lookup_excludes_non_prayer_tagged_verses(self, _score):
        original = quran_engine.quran
        quran_engine.quran = [
            {"topic": "prayer", "surah": "Al-Ankabut", "surah_number": 29, "ayah": 45, "text": "Prayer restrains wrongdoing."},
            {"topic": "parents", "surah": "Al-Isra", "surah_number": 17, "ayah": 24, "text": "Be merciful to parents."},
        ]
        try:
            results = quran_engine.search_quran("Importance of Salah")
        finally:
            quran_engine.quran = original
        self.assertEqual([item["surah_number"] for item in results], [29])


if __name__ == "__main__":
    unittest.main()
