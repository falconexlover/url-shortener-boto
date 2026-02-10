import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def get_database_path() -> Path:
    """
    Возвращает путь к файлу базы данных.

    Может быть переопределён через переменную окружения DATABASE_PATH,
    что упрощает использование отдельной БД в тестах.
    """
    env_path = os.getenv("DATABASE_PATH")
    if env_path:
        return Path(env_path)
    return BASE_DIR / "data" / "db.sqlite3"


class Settings:
    app_name: str = "URL Shortener"
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"


settings = Settings()

