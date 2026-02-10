import os
from pathlib import Path

import pytest

from app.db import init_db
from app.repositories import LinkRepository
from app.services import (
    CODE_LENGTH,
    UrlShortenerService,
    is_valid_url,
)


@pytest.fixture(autouse=True)
def use_tmp_database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_path = tmp_path / "test_db.sqlite3"
    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    init_db()
    yield
    # Файл БД будет удалён вместе с tmp_path


def test_is_valid_url_accepts_http_and_https():
    assert is_valid_url("http://example.com")
    assert is_valid_url("https://example.com/path")


def test_is_valid_url_rejects_invalid_urls():
    assert not is_valid_url("example.com")
    assert not is_valid_url("ftp://example.com")
    assert not is_valid_url("")


def test_generate_unique_code_creates_code_of_expected_length():
    service = UrlShortenerService()
    code = service.create_short_link("https://example.com")
    assert len(code) == CODE_LENGTH


def test_create_and_get_original_url_roundtrip():
    service = UrlShortenerService()
    url = "https://example.com/page"
    code = service.create_short_link(url)
    resolved_url = service.get_original_url(code)
    assert resolved_url == url


def test_create_short_link_with_custom_code_success():
    service = UrlShortenerService()
    url = "https://example.com/custom"
    code = "MyCode123"
    created_code = service.create_short_link_with_code(url, code)
    assert created_code == code
    resolved_url = service.get_original_url(code)
    assert resolved_url == url


def test_create_short_link_with_existing_code_raises_409():
    service = UrlShortenerService()
    url = "https://example.com/one"
    code = "Dup123"
    service.create_short_link_with_code(url, code)

    from fastapi import HTTPException, status

    with pytest.raises(HTTPException) as exc_info:
        service.create_short_link_with_code("https://example.com/two", code)
    assert exc_info.value.status_code == status.HTTP_409_CONFLICT


def test_update_link_success():
    service = UrlShortenerService()
    original_url = "https://example.com/old"
    new_url = "https://example.com/new"
    code = service.create_short_link(original_url)

    service.update_link(code, new_url)
    resolved_url = service.get_original_url(code)
    assert resolved_url == new_url


def test_delete_link_success():
    service = UrlShortenerService()
    url = "https://example.com/delete"
    code = service.create_short_link(url)

    service.delete_link(code)

    from fastapi import HTTPException, status

    with pytest.raises(HTTPException) as exc_info:
        service.get_original_url(code)
    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND

