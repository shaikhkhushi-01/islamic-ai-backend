import os

os.environ.setdefault("SECRET_KEY", "integration-test-only-secret-key")
os.environ.setdefault("GROQ_API_KEY", "ci-placeholder-key")

from fastapi.testclient import TestClient

import auth
import database
import main
import services.auth_service as auth_service
import services.chat_service as chat_service
import services.feedback_service as feedback_service
import services.history_service as history_service
import services.seed_service as seed_service


def test_greeting_and_scripture_chat_replies_are_saved_to_history(monkeypatch, tmp_path):
    db_path = str(tmp_path / "chat-history.sqlite3")
    for module in (
        database,
        auth,
        auth_service,
        chat_service,
        feedback_service,
        history_service,
        seed_service,
    ):
        monkeypatch.setattr(module, "DB_PATH", db_path)

    with TestClient(main.app) as client:
        registered = client.post(
            "/register",
            json={
                "username": "history-test",
                "email": "history-test@example.com",
                "password": "Strong-test-pass-123",
            },
        )
        assert registered.status_code == 200, registered.text

        login = client.post(
            "/login",
            data={
                "username": "history-test@example.com",
                "password": "Strong-test-pass-123",
            },
        )
        assert login.status_code == 200, login.text
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        greeting = client.post(
            "/chat",
            json={"message": "hello"},
            headers=headers,
        )
        assert greeting.status_code == 200, greeting.text

        scripture = client.post(
            "/chat",
            json={"message": "patience"},
            headers=headers,
        )
        assert scripture.status_code == 200, scripture.text
        assert scripture.json()["references"]

        history = client.get("/history", headers=headers)
        assert history.status_code == 200, history.text
        entries = history.json()["history"]
        assert [entry["question"] for entry in entries] == ["hello", "patience"]
        assert [entry["answer"] for entry in entries] == [
            greeting.json()["reply"], scripture.json()["reply"]
        ]
        assert all(entry["id"] and entry["created_at"] for entry in entries)
