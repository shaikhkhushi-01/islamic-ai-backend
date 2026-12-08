import os
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("SECRET_KEY", "backup-route-test-only-secret")

import main
from auth import get_current_user, require_admin


TABLES = ("users", "chat_history", "feedback", "knowledge", "chat_memory")


def make_database(path: Path):
    with sqlite3.connect(path) as conn:
        for table in TABLES:
            conn.execute(f"CREATE TABLE {table} (id INTEGER PRIMARY KEY, value TEXT)")
        conn.execute("INSERT INTO users(value) VALUES ('backup-test-user')")


@pytest.fixture
def client(monkeypatch, tmp_path):
    import routes.backup_routes as backup_routes

    monkeypatch.setattr(backup_routes, "DB_PATH", str(tmp_path / "db with spaces #1.sqlite"))
    monkeypatch.delenv("DATABASE_URL", raising=False)
    main.app.dependency_overrides[require_admin] = lambda: {"id": 1, "role": "admin"}
    yield TestClient(main.app)
    main.app.dependency_overrides.pop(require_admin, None)


def test_admin_backup_returns_integrity_checked_snapshot_and_preserves_source(client):
    import routes.backup_routes as backup_routes

    source = Path(backup_routes.DB_PATH)
    make_database(source)
    before = source.read_bytes()

    response = client.get("/admin/backup/sqlite")

    assert response.status_code == 200
    assert response.headers["x-backup-integrity"] == "ok"
    assert "islamic-ai-backup.sqlite" in response.headers["content-disposition"]
    backup_path = source.parent / "downloaded-backup.sqlite"
    backup_path.write_bytes(response.content)
    with sqlite3.connect(backup_path) as conn:
        assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert conn.execute("SELECT value FROM users").fetchone()[0] == "backup-test-user"
    assert source.read_bytes() == before


def test_backup_requires_admin_role(client):
    main.app.dependency_overrides.pop(require_admin, None)
    main.app.dependency_overrides[get_current_user] = lambda: {"id": 2, "role": "user"}
    response = client.get("/admin/backup/sqlite")
    main.app.dependency_overrides.pop(get_current_user, None)
    assert response.status_code == 403


def test_backup_refuses_postgres_mode(client, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://example.invalid/db")
    response = client.get("/admin/backup/sqlite")
    assert response.status_code == 409


def test_backup_returns_not_found_when_sqlite_file_missing(client):
    response = client.get("/admin/backup/sqlite")
    assert response.status_code == 404


def test_backup_rejects_database_missing_required_tables(client):
    import routes.backup_routes as backup_routes

    with sqlite3.connect(backup_routes.DB_PATH) as conn:
        conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY)")
    response = client.get("/admin/backup/sqlite")
    assert response.status_code == 500
    assert "missing" in response.json()["detail"].lower()
