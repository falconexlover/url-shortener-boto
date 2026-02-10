from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, RedirectResponse

from .db import init_db
from .logging_config import configure_logging
from .models import (
    MessageResponse,
    ShortenRequest,
    ShortenResponse,
    ShortenWithCodeRequest,
    UpdateLinkRequest,
)
from .services import UrlShortenerService


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    init_db()
    yield


app = FastAPI(title="URL Shortener", lifespan=lifespan)

service = UrlShortenerService()


@app.post(
    "/shorten",
    response_model=ShortenResponse,
    status_code=status.HTTP_201_CREATED,
)
def shorten_url(request_body: ShortenRequest, request: Request) -> ShortenResponse:
    """
    Принимает длинную ссылку и возвращает короткий URL.
    """
    code = service.create_short_link(request_body.url)
    base_url = str(request.base_url).rstrip("/")
    short_url = f"{base_url}/{code}"
    return ShortenResponse(short_url=short_url, code=code)


@app.post(
    "/shorten/custom",
    response_model=ShortenResponse,
    status_code=status.HTTP_201_CREATED,
)
def shorten_url_with_custom_code(
    request_body: ShortenWithCodeRequest,
    request: Request,
) -> ShortenResponse:
    """
    Создаёт короткую ссылку с заданным пользователем кодом.
    """
    code = service.create_short_link_with_code(request_body.url, request_body.code)
    base_url = str(request.base_url).rstrip("/")
    short_url = f"{base_url}/{code}"
    return ShortenResponse(short_url=short_url, code=code)


@app.patch(
    "/links/{code}",
    response_model=MessageResponse,
)
def update_link(code: str, request_body: UpdateLinkRequest) -> MessageResponse:
    """
    Обновляет целевой URL для существующей ссылки.
    """
    service.update_link(code, request_body.url)
    return MessageResponse(detail="Ссылка обновлена")


@app.delete(
    "/links/{code}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_link(code: str) -> None:
    """
    Удаляет ссылку по коду.
    """
    service.delete_link(code)
    return None


@app.get("/{code}")
def redirect(code: str):
    """
    Делает редирект по короткому коду.
    """
    original_url = service.get_original_url(code)
    return RedirectResponse(url=original_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # В реальном проекте здесь можно логировать стек-трейсы и метаданные запроса.
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Внутренняя ошибка сервера"},
    )

