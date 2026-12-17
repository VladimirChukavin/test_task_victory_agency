"""Точка входа для запуска приложения.

Переменные окружения:

HOST
    адрес, на котором слушает сервер (по умолчанию 127.0.0.1);
PORT
    порт сервера (по умолчанию 5000);
FLASK_DEBUG
    значение "1" включает режим отладки.
"""

from __future__ import annotations

import os

from app import create_app

app = create_app()


if __name__ == "__main__":
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
