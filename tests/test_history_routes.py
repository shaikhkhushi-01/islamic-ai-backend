import os

os.environ.setdefault("SECRET_KEY", "history-route-test-only-secret")

from fastapi.testclient import TestClient

import main
from auth import get_current_user


def test_history_returns_stable_ids_timestamps_and_only_current_users(monkeypatch):
    import routes.history_routes as history_routes

    calls = []
    monkeypatch.setattr(
        history_routes,
        "get_history",
        lambda user_id: calls.append(user_id) or [
            (41, "First question", "First answer", "2026-01-01T10:00:00"),
            (42, "Second question", "Second answer", "2026-01-02T10:00:00"),
        ],
    )
    main.app.dependency_overrides[get_current_user] = lambda: {
        "id": 7, "username": "test-user", "role": "user"
    }
    try:
        response = TestClient(main.app).get("/history")
    finally:
        main.app.dependency_overrides.pop(get_current_user, None)

    assert response.status_code == 200
    assert calls == [7]
    assert response.json() == {
        "history": [
            {
                "id": 41,
                "question": "First question",
                "answer": "First answer",
                "created_at": "2026-01-01T10:00:00",
            },
            {
                "id": 42,
                "question": "Second question",
                "answer": "Second answer",
                "created_at": "2026-01-02T10:00:00",
            },
        ]
    }


def test_history_requires_authentication():
    response = TestClient(main.app).get("/history")
    assert response.status_code == 401
