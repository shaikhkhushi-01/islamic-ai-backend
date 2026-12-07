import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from services import memory_service


class RelatedTopicTests(unittest.TestCase):
    def test_unrelated_short_topic_is_not_suggested(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path = os.path.join(directory, "knowledge.db")
            conn = sqlite3.connect(db_path)
            conn.execute("""
                CREATE TABLE knowledge (
                    topic TEXT,
                    type TEXT
                )
            """)
            conn.executemany(
                "INSERT INTO knowledge(topic, type) VALUES (?, ?)",
                [
                    ("trust", "guidance"),
                    ("music", "guidance"),
                    ("stress", "guidance"),
                    ("gratitude", "guidance"),
                ],
            )
            conn.commit()
            conn.close()

            with patch.object(memory_service, "DB_PATH", db_path):
                suggestions = memory_service.get_related_topics("trust")

            self.assertNotIn("music", suggestions)
            self.assertNotIn("stress", suggestions)


if __name__ == "__main__":
    unittest.main()
