import os
import sqlite3
from types import SimpleNamespace

os.environ.setdefault("SECRET_KEY", "groq-e2e-test-only-secret")

from fastapi.testclient import TestClient

import ai_engine
import auth
import database
import main
import services.auth_service as auth_service
import services.chat_service as chat_service
import services.feedback_service as feedback_service
import services.history_service as history_service
import services.seed_service as seed_service


def _client_with_isolated_database(monkeypatch, tmp_path):
    db_path = str(tmp_path / "groq-e2e.sqlite3")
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
    return TestClient(main.app)


def _register_and_login(client):
    registered = client.post(
        "/register",
        json={
            "username": "Groq Flow User",
            "email": "groq-flow@example.com",
            "password": "Strong-test-pass-123",
        },
    )
    assert registered.status_code == 200, registered.text

    logged_in = client.post(
        "/login",
        data={
            "username": "groq-flow@example.com",
            "password": "Strong-test-pass-123",
        },
    )
    assert logged_in.status_code == 200, logged_in.text
    token = logged_in.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_login_to_mocked_groq_chat_and_history_flow(monkeypatch, tmp_path):
    client = _client_with_isolated_database(monkeypatch, tmp_path)
    monkeypatch.setattr(chat_service, "rewrite_query", lambda message: message)
    monkeypatch.setattr(chat_service, "search_quran", lambda message: [])
    monkeypatch.setattr(chat_service, "search_hadith", lambda message: [])
    monkeypatch.setattr(
        chat_service,
        "retrieve_context",
        lambda message, session_id, is_follow_up=False: {
            "context": "A verified test context about patience.",
            "related": ["Patience", "Gratitude"],
            "topic": "patience",
        },
    )
    monkeypatch.setattr(chat_service, "has_enough_context", lambda context: True)
    monkeypatch.setattr(
        chat_service,
        "build_prompt",
        lambda message, context: f"TEST PROMPT: {message} | {context}",
    )
    monkeypatch.setattr(
        chat_service,
        "ask_groq",
        lambda prompt: "A mocked Groq answer grounded in the supplied context.",
    )
    monkeypatch.setattr(chat_service, "validate_response", lambda reply: True)
    monkeypatch.setattr(chat_service, "get_reference", lambda topic: "Test source")
    monkeypatch.setattr(
        chat_service, "calculate_confidence", lambda context: "test confidence"
    )

    with client:
        headers = _register_and_login(client)
        response = client.post(
            "/chat",
            json={"message": "How can I practice patience?"},
            headers=headers,
        )

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["reply"] == (
            "A mocked Groq answer grounded in the supplied context."
        )
        assert body["reference"] == "Test source"
        assert body["source"] == "A verified test context about patience."

        history = client.get("/history", headers=headers)
        assert history.status_code == 200
        entries = history.json()["history"]
        assert len(entries) == 1
        assert entries[0]["question"] == "How can I practice patience?"
        assert entries[0]["answer"] == "A mocked Groq answer grounded in the supplied context."
        assert entries[0]["id"]
        assert entries[0]["created_at"]


def test_groq_client_request_uses_configured_model_and_returns_content(monkeypatch):
    captured = {}

    def fake_create(**kwargs):
        captured.update(kwargs)
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content="Mock provider response")
                )
            ]
        )

    fake_client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(create=fake_create)
        )
    )
    monkeypatch.setattr(ai_engine, "groq_client", fake_client)

    result = ai_engine.ask_groq("Explain patience using this evidence.")

    assert result == "Mock provider response"
    assert captured["model"] == ai_engine.GROQ_MODEL
    assert captured["messages"] == [
        {
            "role": "user",
            "content": "Explain patience using this evidence.",
        }
    ]


def test_groq_flow_does_not_call_provider_when_retrieval_has_no_context(
    monkeypatch, tmp_path
):
    client = _client_with_isolated_database(monkeypatch, tmp_path)
    monkeypatch.setattr(chat_service, "rewrite_query", lambda message: message)
    monkeypatch.setattr(chat_service, "search_quran", lambda message: [])
    monkeypatch.setattr(chat_service, "search_hadith", lambda message: [])
    monkeypatch.setattr(
        chat_service,
        "retrieve_context",
        lambda message, session_id, is_follow_up=False: {
            "context": "",
            "related": [],
            "topic": None,
        },
    )
    provider_calls = []
    monkeypatch.setattr(
        chat_service, "ask_groq", lambda prompt: provider_calls.append(prompt)
    )

    with client:
        headers = _register_and_login(client)
        response = client.post(
            "/chat",
            json={"message": "A question outside the available corpus"},
            headers=headers,
        )

    assert response.status_code == 200
    assert "couldn't find authentic Islamic knowledge" in response.json()["reply"]
    assert provider_calls == []
