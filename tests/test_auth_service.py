import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from models.schemas import RegisterUser
from services import auth_service


class AuthServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "auth_test.db")
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                email TEXT UNIQUE,
                password TEXT,
                role TEXT DEFAULT 'user'
            )
        """)
        conn.commit()
        conn.close()
        self.db_patch = patch.object(auth_service, "DB_PATH", self.db_path)
        self.db_patch.start()
        self.token_patch = patch.object(
            auth_service, "create_access_token", return_value="test-token"
        )
        self.token_patch.start()

    def tearDown(self):
        self.token_patch.stop()
        self.db_patch.stop()
        self.temp_dir.cleanup()

    def test_sign_in_accepts_email_case_insensitively(self):
        user = RegisterUser(
            username="Khushi",
            email="Khushi@example.com",
            password="correct-horse-battery",
        )
        self.assertTrue(auth_service.register_user(user))
        self.assertEqual(
            auth_service.login_user("KHUSHI@EXAMPLE.COM", "correct-horse-battery"),
            "test-token",
        )

    def test_sign_in_accepts_username(self):
        user = RegisterUser(
            username="Khushi",
            email="khushi@example.com",
            password="correct-horse-battery",
        )
        self.assertTrue(auth_service.register_user(user))
        self.assertEqual(
            auth_service.login_user("khushi", "correct-horse-battery"),
            "test-token",
        )

    def test_sign_in_accepts_username_case_insensitively(self):
        user = RegisterUser(
            username="Khushi",
            email="khushi@example.com",
            password="correct-horse-battery",
        )
        self.assertTrue(auth_service.register_user(user))
        self.assertEqual(
            auth_service.login_user("KHUSHI", "correct-horse-battery"),
            "test-token",
        )

    def test_wrong_password_is_rejected(self):
        user = RegisterUser(
            username="Khushi",
            email="khushi@example.com",
            password="correct-horse-battery",
        )
        self.assertTrue(auth_service.register_user(user))
        self.assertIsNone(auth_service.login_user("khushi@example.com", "wrong-password"))


if __name__ == "__main__":
    unittest.main()
