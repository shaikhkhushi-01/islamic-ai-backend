import os
import sqlite3

# auth.py reads SECRET_KEY at import time; use a test-only key.
os.environ.setdefault("SECRET_KEY", "integration-test-only-secret-key")

from fastapi.testclient import TestClient

import auth
import database
import main
import services.auth_service as auth_service
import services.chat_service as chat_service
import services.feedback_service as feedback_service
import services.history_service as history_service
import services.seed_service as seed_service


def _set_database_path(monkeypatch, path):
    # Several modules import DB_PATH directly, so point each one at the
    # same isolated SQLite database for the duration of a test.
    for module in (
        database,
        auth,
        auth_service,
        chat_service,
        feedback_service,
        history_service,
        seed_service,
    ):
        monkeypatch.setattr(module, "DB_PATH", str(path))


def _register_and_login(client, email="integration@example.com", username="integration-user"):
    response = client.post(
        "/register",
        json={
            "username": username,
            "email": email,
            "password": "Strong-test-pass-123",
        },
    )
    assert response.status_code == 200, response.text

    response = client.post(
        "/login",
        data={
            "username": email,
            "password": "Strong-test-pass-123",
        },
    )
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    assert response.json()["token_type"].lower() == "bearer"
    return {"Authorization": f"Bearer {token}"}


def _client(monkeypatch, tmp_path):
    _set_database_path(monkeypatch, tmp_path / "integration.sqlite3")
    with TestClient(main.app) as client:
        yield client


def test_register_login_and_duplicate_registration(monkeypatch, tmp_path):
    for client in _client(monkeypatch, tmp_path):
        response = client.post(
            "/register",
            json={
                "username": "  Test User  ",
                "email": "  TEST@example.com ",
                "password": "Strong-test-pass-123",
            },
        )
        assert response.status_code == 200

        duplicate = client.post(
            "/register",
            json={
                "username": "Another User",
                "email": "test@example.com",
                "password": "Strong-test-pass-123",
            },
        )
        assert duplicate.status_code == 400

        login = client.post(
            "/login",
            data={
                "username": "test@example.com",
                "password": "Strong-test-pass-123",
            },
        )
        assert login.status_code == 200
        assert login.json()["access_token"]
        assert login.json()["token_type"] == "bearer"


def test_login_rejects_invalid_password(monkeypatch, tmp_path):
    for client in _client(monkeypatch, tmp_path):
        client.post(
            "/register",
            json={
                "username": "Test User",
                "email": "test@example.com",
                "password": "Strong-test-pass-123",
            },
        )
        response = client.post(
            "/login",
            data={"username": "test@example.com", "password": "wrong-password"},
        )
        assert response.status_code == 400


def test_chat_requires_authentication(monkeypatch, tmp_path):
    for client in _client(monkeypatch, tmp_path):
        response = client.post("/chat", json={"message": "patience"})
        assert response.status_code == 401


def test_authenticated_chat_returns_quran_citation_metadata(monkeypatch, tmp_path):
    for client in _client(monkeypatch, tmp_path):
        headers = _register_and_login(client)
        response = client.post(
            "/chat",
            json={"message": "patience"},
            headers=headers,
        )
        assert response.status_code == 200, response.text
        body = response.json()
        assert "Indeed, Allah is with the patient." in body["reply"]
        assert body["source"] == "Local Quran excerpt dataset"
        assert body["references"]
        citation = body["references"][0]
        assert citation["label"] == "Qur'an 2:153"
        assert citation["url"].startswith("https://")
        assert citation["type"] == "quran"
        assert citation["attribution"]


def test_history_is_scoped_to_authenticated_user_and_can_be_cleared(monkeypatch, tmp_path):
    for client in _client(monkeypatch, tmp_path):
        first_headers = _register_and_login(
            client, "first@example.com", "first-user"
        )
        second_headers = _register_and_login(
            client, "second@example.com", "second-user"
        )

        with sqlite3.connect(database.DB_PATH) as conn:
            first_id = conn.execute(
                "SELECT id FROM users WHERE email=?", ("first@example.com",)
            ).fetchone()[0]
            second_id = conn.execute(
                "SELECT id FROM users WHERE email=?", ("second@example.com",)
            ).fetchone()[0]
            conn.execute(
                """INSERT INTO chat_history
                   (user_id, question, answer, intent, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (first_id, "first question", "first answer", "test", "2026-01-01"),
            )
            conn.execute(
                """INSERT INTO chat_history
                   (user_id, question, answer, intent, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (second_id, "second question", "second answer", "test", "2026-01-01"),
            )

        first_history = client.get("/history", headers=first_headers)
        assert first_history.status_code == 200
        first_entries = first_history.json()["history"]
        assert len(first_entries) == 1
        assert first_entries[0]["question"] == "first question"
        assert first_entries[0]["answer"] == "first answer"
        assert first_entries[0]["id"]
        assert first_entries[0]["created_at"] == "2026-01-01"

        cleared = client.delete("/clear", headers=first_headers)
        assert cleared.status_code == 200
        assert cleared.json()["message"] == "Chat cleared successfully"

        assert client.get("/history", headers=first_headers).json()["history"] == []
        second_entries = client.get("/history", headers=second_headers).json()["history"]
        assert len(second_entries) == 1
        assert second_entries[0]["question"] == "second question"
        assert second_entries[0]["answer"] == "second answer"
        assert second_entries[0]["id"]
        assert second_entries[0]["created_at"] == "2026-01-01"


def test_feedback_requires_auth_and_is_saved_for_current_user(monkeypatch, tmp_path):
    for client in _client(monkeypatch, tmp_path):
        unauthenticated = client.post(
            "/feedback/",
            json={"question": "Q", "answer": "A", "rating": "helpful"},
        )
        assert unauthenticated.status_code == 401

        headers = _register_and_login(client)
        response = client.post(
            "/feedback/",
            json={
                "question": "Was this answer useful?",
                "answer": "A test answer",
                "rating": "helpful",
            },
            headers=headers,
        )
        assert response.status_code == 200
        assert response.json()["message"] == "Feedback saved successfully"

        with sqlite3.connect(database.DB_PATH) as conn:
            row = conn.execute(
                "SELECT question, answer, rating FROM feedback"
            ).fetchone()
        assert row == (
            "Was this answer useful?",
            "A test answer",
            "helpful",
        )


def test_chat_rejects_empty_message(monkeypatch, tmp_path):
    for client in _client(monkeypatch, tmp_path):
        headers = _register_and_login(client)
        response = client.post(
            "/chat",
            json={"message": "   "},
            headers=headers,
        )
        assert response.status_code == 200
        assert response.json()["reply"] == "Please ask something meaningful."


def test_registration_rejects_invalid_email_and_weak_password(monkeypatch, tmp_path):
    for client in _client(monkeypatch, tmp_path):
        invalid_email = client.post(
            "/register",
            json={
                "username": "Test User",
                "email": "not-an-email",
                "password": "Strong-test-pass-123",
            },
        )
        assert invalid_email.status_code == 422

        weak_password = client.post(
            "/register",
            json={
                "username": "Test User",
                "email": "test@example.com",
                "password": "short",
            },
        )
        assert weak_password.status_code == 422


def test_history_and_feedback_reject_missing_authentication(monkeypatch, tmp_path):
    for client in _client(monkeypatch, tmp_path):
        assert client.get("/history").status_code == 401
        assert client.delete("/clear").status_code == 401
        assert client.post(
            "/feedback/",
            json={"question": "Q", "answer": "A", "rating": "helpful"},
        ).status_code == 401
