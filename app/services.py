import logging
import secrets
import string
from urllib.parse import urlparse

from fastapi import HTTPException, status

from .repositories import LinkRepository


logger = logging.getLogger(__name__)

CODE_ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6
MAX_GENERATION_ATTEMPTS = 10
MIN_CODE_LENGTH = 3
MAX_CODE_LENGTH = 32


def is_valid_url(url: str) -> bool:
    """
    Простая проверка URL на валидность.
    """
    parsed = urlparse(url)
    return all([parsed.scheme in ("http", "https"), parsed.netloc])


def is_valid_code(code: str) -> bool:
    """
    Проверяет, что код состоит только из разрешённых символов и имеет допустимую длину.
    """
    if not (MIN_CODE_LENGTH <= len(code) <= MAX_CODE_LENGTH):
        return False
    return all(ch in CODE_ALPHABET for ch in code)


class UrlShortenerService:
    def __init__(self, repository: LinkRepository | None = None) -> None:
        self.repository = repository or LinkRepository()

    def _generate_unique_code(self) -> str:
        for _ in range(MAX_GENERATION_ATTEMPTS):
            code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
            existing = self.repository.get_by_code(code)
            if existing is None:
                return code
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Не удалось сгенерировать уникальный код",
        )

    def create_short_link(self, url: str) -> str:
        if not is_valid_url(url):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Некорректный URL",
            )
        code = self._generate_unique_code()
        self.repository.create_link(code=code, original_url=url)
        logger.info("Создана короткая ссылка (автокод): %s -> %s", code, url)
        return code

    def create_short_link_with_code(self, url: str, code: str) -> str:
        if not is_valid_url(url):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Некорректный URL",
            )
        if not is_valid_code(code):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Некорректный формат кода",
            )
        if self.repository.exists_code(code):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Код уже занят",
            )
        self.repository.create_link(code=code, original_url=url)
        logger.info("Создана короткая ссылка (пользовательский код): %s -> %s", code, url)
        return code

    def update_link(self, code: str, new_url: str) -> None:
        if not is_valid_url(new_url):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Некорректный URL",
            )
        existing = self.repository.get_by_code(code)
        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Код не найден",
            )
        updated = self.repository.update_url(code, new_url)
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Не удалось обновить ссылку",
            )
        logger.info("Обновлена ссылка: %s -> %s (ранее %s)", code, new_url, existing["original_url"])

    def delete_link(self, code: str) -> None:
        deleted = self.repository.delete_by_code(code)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Код не найден",
            )
        logger.info("Удалена ссылка с кодом: %s", code)

    def get_original_url(self, code: str) -> str:
        link = self.repository.get_by_code(code)
        if link is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Код не найден",
            )
        # Увеличиваем счётчик переходов
        self.repository.increment_clicks(code)
        logger.info("Переход по ссылке: %s -> %s", code, link["original_url"])
        return str(link["original_url"])

