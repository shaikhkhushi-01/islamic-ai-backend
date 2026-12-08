import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from services import seed_service


class SeedServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test.db")
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """CREATE TABLE knowledge (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT, content TEXT, type TEXT,
                    detailed_content TEXT, reference TEXT
                )"""
            )
            conn.execute(
                """CREATE TABLE users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE, email TEXT UNIQUE,
                    password TEXT, role TEXT DEFAULT 'user'
                )"""
            )

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_seed(self, environ):
        with patch.object(seed_service, "DB_PATH", self.db_path), \
             patch.dict(os.environ, environ, clear=True), \
             patch.object(seed_service, "hash_password", side_effect=lambda value: "HASH:" + value):
            seed_service.seed_data()

    def test_startup_does_not_create_hardcoded_default_admin(self):
        self.run_seed({})
        with sqlite3.connect(self.db_path) as conn:
            users = conn.execute("SELECT username, email, role FROM users").fetchall()
        self.assertEqual(users, [])

    def test_existing_admin_credentials_are_not_overwritten(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
                ("owner", "owner@example.org", "existing-hash", "admin"),
            )
        self.run_seed({
            "ADMIN_EMAIL": "owner@example.org",
            "ADMIN_USERNAME": "new-name",
            "ADMIN_PASSWORD": "new-password",
        })
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT username, password, role FROM users WHERE email=?",
                ("owner@example.org",),
            ).fetchone()
        self.assertEqual(row, ("owner", "existing-hash", "admin"))

    def test_admin_is_created_once_when_explicitly_configured(self):
        settings = {
            "ADMIN_EMAIL": "admin@example.org",
            "ADMIN_USERNAME": "admin",
            "ADMIN_PASSWORD": "a-long-test-password",
        }
        self.run_seed(settings)
        self.run_seed(settings)
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT username, email, password, role FROM users"
            ).fetchall()
        self.assertEqual(rows, [("admin", "admin@example.org", "HASH:a-long-test-password", "admin")])

    def test_existing_short_prayer_seed_is_refreshed_with_cited_detail(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """INSERT INTO knowledge
                   (topic, content, type, detailed_content, reference)
                   VALUES (?, ?, ?, ?, ?)""",
                ("prayer", "Old short prayer note", "knowledge", None, None),
            )

        self.run_seed({})
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                """SELECT content, detailed_content, reference
                   FROM knowledge WHERE topic='prayer'"""
            ).fetchall()

        self.assertEqual(len(rows), 1)
        content, detailed, reference = rows[0]
        self.assertIn("appointed times", content)
        self.assertGreater(len(detailed), 100)
        self.assertIn("Qur'an 4:103", reference)
        self.assertIn("Sahih al-Bukhari 349", reference)


if __name__ == "__main__":
    unittest.main()
