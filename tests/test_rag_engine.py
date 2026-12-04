import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import rag_engine
from services.ranking_service import keyword_score, rank_results


class RagEngineTests(unittest.TestCase):
    def test_normalize_text_removes_punctuation_and_collapses_spaces(self):
        self.assertEqual(rag_engine.normalize_text("  Salah,   is GREAT! "), "salah is great")

    def test_calculate_score_rewards_shared_query_terms(self):
        exact = rag_engine.calculate_score("why do we pray", "why do we pray in Islam")
        unrelated = rag_engine.calculate_score("why do we pray", "the history of astronomy")
        self.assertGreater(exact, unrelated)
        self.assertGreaterEqual(exact, 0)
        self.assertLessEqual(exact, 100)

    def test_unrelated_query_has_low_score(self):
        self.assertLess(rag_engine.calculate_score("astronomy galaxies", "how to perform salah"), 28)

    def test_build_index_chunks_database_content(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path = os.path.join(directory, "knowledge.db")
            with sqlite3.connect(db_path) as conn:
                conn.execute(
                    """CREATE TABLE knowledge (
                        topic TEXT, detailed_content TEXT, content TEXT
                    )"""
                )
                conn.execute(
                    "INSERT INTO knowledge VALUES (?, ?, ?)",
                    ("prayer", None, "Salah is an act of worship."),
                )
            with patch.object(rag_engine, "DB_PATH", db_path):
                index, chunks = rag_engine.build_index()
        self.assertIsNone(index)
        self.assertEqual(chunks, [{"topic": "prayer", "text": "Salah is an act of worship."}])

    def test_topic_ranking_filters_unrelated_topics_and_keeps_dict_shape(self):
        results = [
            {"topic": "prayer"},
            {"topic": "fasting"},
            {"topic": "charity"},
        ]
        ranked = rank_results("astronomy galaxies", results)
        self.assertEqual(ranked, [])
        self.assertEqual(keyword_score("prayer", "prayer"), 100.0)
        self.assertEqual(rank_results("prayer", results), [{"topic": "prayer"}])


if __name__ == "__main__":
    unittest.main()
