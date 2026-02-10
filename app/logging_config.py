import logging


def configure_logging() -> None:
    """
    Базовая настройка логирования для приложения.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    )

