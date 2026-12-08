import os
from pathlib import Path

os.environ.setdefault("SECRET_KEY", "frontend-contract-test-only-secret")

from fastapi.testclient import TestClient

import main


ROOT = Path(__file__).resolve().parents[1]
FRONTEND_ORIGIN = "https://islamic-ai-frontend.vercel.app"
BACKEND_ORIGIN = "https://islamic-ai-backend-b4z6.onrender.com"


def test_chat_frontend_targets_render_backend_and_sends_bearer_json():
    html = (ROOT / "index.html").read_text(encoding="utf-8")

    assert 'const API_URL = "/api";' in html
    assert 'fetch(\n                `\u0024{API_URL}/chat`' in html
    assert '"Content-Type":' in html
    assert '"application/json"' in html
    assert '"Authorization":' in html
    assert '"Bearer " + token' in html
    assert 'JSON.stringify({\n                        message: message' in html


def test_chat_frontend_renders_structured_scripture_references():
    html = (ROOT / "index.html").read_text(encoding="utf-8")

    assert "Array.isArray(data.references)" in html
    assert "reference.label" in html
    assert "reference.url" in html
    assert 'link.rel = "noopener noreferrer"' in html


def test_login_frontend_matches_register_and_login_api_contract():
    html = (ROOT / "login.html").read_text(encoding="utf-8")

    assert 'const API_URL = "/api";' in html
    assert 'fetch(API_URL + "/register"' in html
    assert 'fetch(API_URL + "/login"' in html
    assert 'body.set("username", email)' in html
    assert 'body.set("password", password)' in html
    assert 'localStorage.setItem("token", data.access_token)' in html


def test_chat_history_export_is_per_account_json_download():
    html = (ROOT / "index.html").read_text(encoding="utf-8")

    assert 'onclick="downloadMyHistory()"' in html
    assert 'function downloadMyHistory()' in html
    assert 'format: "islamic-ai-chat-history"' in html
    assert "history: historyEntries.map" in html
    assert "if (token) {\\n    loadHistory(false);\\n}" in html
    assert 'link.download = "islamic-ai-chat-history-backup.json"' in html


def test_production_frontend_origin_passes_chat_cors_preflight():
    client = TestClient(main.app)
    response = client.options(
        "/chat",
        headers={
            "Origin": FRONTEND_ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == FRONTEND_ORIGIN
    assert "authorization" in response.headers["access-control-allow-headers"].lower()
    assert "POST" in response.headers["access-control-allow-methods"]


def test_health_endpoint_contract():
    response = TestClient(main.app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_vercel_api_rewrite_targets_render_backend():
    import json

    config = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    assert config["rewrites"] == [{
        "source": "/api/:path*",
        "destination": f"{BACKEND_ORIGIN}/:path*",
    }]
