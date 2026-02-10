from datetime import UTC, datetime
from typing import Optional

from .db import get_connection


class LinkRepository:
    """
    Слой доступа к данным для сущности ссылки.
    """

    def create_link(self, code: str, original_url: str) -> None:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            created_at = datetime.now(UTC).isoformat()
            cursor.execute(
                """
                INSERT INTO links (code, original_url, created_at, clicks)
                VALUES (?, ?, ?, 0)
                """,
                (code, original_url, created_at),
            )
            conn.commit()
        finally:
            conn.close()

    def get_by_code(self, code: str) -> Optional[dict]:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, code, original_url, created_at, clicks FROM links WHERE code = ?",
                (code,),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return dict(row)
        finally:
            conn.close()

    def increment_clicks(self, code: str) -> None:
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE links SET clicks = clicks + 1 WHERE code = ?",
                (code,),
            )
            conn.commit()
        finally:
            conn.close()

    def delete_by_code(self, code: str) -> bool:
        """
        Удаляет ссылку по коду. Возвращает True, если запись была удалена.
        """
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM links WHERE code = ?", (code,))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def update_url(self, code: str, new_url: str) -> bool:
        """
        Обновляет целевой URL для указанного кода. Возвращает True при успешном обновлении.
        """
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE links SET original_url = ? WHERE code = ?",
                (new_url, code),
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()

    def exists_code(self, code: str) -> bool:
        """
        Проверяет существование ссылки с переданным кодом.
        """
        conn = get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT 1 FROM links WHERE code = ? LIMIT 1",
                (code,),
            )
            return cursor.fetchone() is not None
        finally:
            conn.close()

