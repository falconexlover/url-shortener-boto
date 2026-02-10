from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.db import init_db
from app.main import app


@pytest.fixture(autouse=True)
def use_tmp_database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_path = tmp_path / "test_api_db.sqlite3"
    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    init_db()
    yield


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_shorten_and_redirect_success(client: TestClient):
    response = client.post("/shorten", json={"url": "https://example.com/resource"})
    assert response.status_code == 201
    data = response.json()
    assert "short_url" in data
    assert "code" in data

    # Переход по короткой ссылке
    code = data["code"]
    redirect_response = client.get(f"/{code}", follow_redirects=False)
    assert redirect_response.status_code == 307
    assert redirect_response.headers["Location"] == "https://example.com/resource"


def test_shorten_invalid_url_returns_400(client: TestClient):
    response = client.post("/shorten", json={"url": "not-a-valid-url"})
    assert response.status_code == 400


def test_redirect_unknown_code_returns_404(client: TestClient):
    response = client.get("/nonexistentcode", follow_redirects=False)
    assert response.status_code == 404


def test_shorten_custom_success(client: TestClient):
    body = {"url": "https://example.com/custom", "code": "MyCustom1"}
    response = client.post("/shorten/custom", json=body)
    assert response.status_code == 201
    data = response.json()
    assert data["code"] == body["code"]

    redirect_response = client.get(f"/{body['code']}", follow_redirects=False)
    assert redirect_response.status_code == 307
    assert redirect_response.headers["Location"] == body["url"]


def test_shorten_custom_conflict_on_existing_code(client: TestClient):
    body = {"url": "https://example.com/one", "code": "DupCode1"}
    first = client.post("/shorten/custom", json=body)
    assert first.status_code == 201

    second = client.post("/shorten/custom", json={"url": "https://example.com/two", "code": "DupCode1"})
    assert second.status_code == 409


def test_shorten_custom_invalid_code_returns_400(client: TestClient):
    # слишком короткий код
    response = client.post("/shorten/custom", json={"url": "https://example.com", "code": "a"})
    assert response.status_code == 400


def test_update_link_success(client: TestClient):
    create_resp = client.post("/shorten", json={"url": "https://example.com/old"})
    code = create_resp.json()["code"]

    update_resp = client.patch(f"/links/{code}", json={"url": "https://example.com/new"})
    assert update_resp.status_code == 200

    redirect_resp = client.get(f"/{code}", follow_redirects=False)
    assert redirect_resp.status_code == 307
    assert redirect_resp.headers["Location"] == "https://example.com/new"


def test_update_link_not_found_returns_404(client: TestClient):
    response = client.patch("/links/unknown", json={"url": "https://example.com/new"})
    assert response.status_code == 404


def test_update_link_invalid_url_returns_400(client: TestClient):
    create_resp = client.post("/shorten", json={"url": "https://example.com/old"})
    code = create_resp.json()["code"]

    response = client.patch(f"/links/{code}", json={"url": "not-a-valid-url"})
    assert response.status_code == 400


def test_delete_link_success(client: TestClient):
    create_resp = client.post("/shorten", json={"url": "https://example.com/delete"})
    code = create_resp.json()["code"]

    delete_resp = client.delete(f"/links/{code}")
    assert delete_resp.status_code == 204

    redirect_resp = client.get(f"/{code}", follow_redirects=False)
    assert redirect_resp.status_code == 404


def test_delete_link_not_found_returns_404(client: TestClient):
    response = client.delete("/links/unknown")
    assert response.status_code == 404

