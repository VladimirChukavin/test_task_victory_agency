"""Настройки приложения."""

import os
from pathlib import Path
from typing import Any

BASE_DIR: Path = Path(__file__).resolve().parent.parent
INSTANCE_DIR: Path = BASE_DIR / "instance"


class Config:
    """Конфигурация по умолчанию.

    Любой ключ можно переопределить, передав словарь в
    :func: app.create_app. Переменные окружения читаются в момент создания
    приложения (:meth: Config.from_env), а не при импорте модуля.

    :ivar DATABASE: путь к файлу базы данных SQLite.
    :vartype DATABASE: str
    :ivar MAX_CONTENT_LENGTH: максимальный размер тела запроса в байтах.
    :vartype MAX_CONTENT_LENGTH: int
    """

    DATABASE: str = str(INSTANCE_DIR / "users.db")
    MAX_CONTENT_LENGTH: int = 16 * 1024

    @classmethod
    def from_env(cls) -> dict[str, Any]:
        """Переопределения конфигурации из переменных окружения.

        Поддерживается переменная DATABASE_PATH.

        :returns: Словарь переопределений конфигурации пустой,
            если переменная не задана.
        :rtype: dict[str, Any]
        """
        overrides: dict[str, Any] = {}
        database_path = os.environ.get("DATABASE_PATH")
        if database_path:
            overrides["DATABASE"] = database_path
        return overrides
