"""Работа с соединением SQLite и инициализация схемы."""

import sqlite3
from pathlib import Path

from flask import Flask, current_app, g


def get_db() -> sqlite3.Connection:
    """Вернуть соединение с БД для текущего запроса.

    Соединение кэшируется в :data: flask.g и закрывается в
    :func: close_db по завершении контекста приложения.

    :returns: соединение SQLite с :attr: sqlite3.Connection.row_factory,
        равным :class: sqlite3.Row.
    :rtype: sqlite3.Connection
    """
    if "db" not in g:
        db_path = Path(current_app.config["DATABASE"])
        db_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        g.db = connection
    return g.db


def close_db(exception: BaseException | None = None) -> None:
    """Закрыть соединение с БД в конце запроса.

    :param exception: исключение, если контекст завершается из-за ошибки
        (сигнатура для :meth: flask.Flask.teardown_appcontext); не
        используется.
    :type exception: BaseException | None
    :returns: None
    :rtype: None
    """
    connection: sqlite3.Connection | None = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db() -> None:
    """Применить схему БД.

    Читает schema.sql из корня пакета и выполняет его через
    :meth: sqlite3.Connection.executescript.

    :returns: None
    :rtype: None
    """
    schema_path = Path(current_app.root_path) / "schema.sql"
    schema = schema_path.read_text(encoding="utf-8")
    connection = get_db()
    connection.executescript(schema)
    connection.commit()


def init_app(app: Flask) -> None:
    """Зарегистрировать teardown и создать таблицы при старте.

    .. note::
       Инициализация схемы выполняется прямо в фабрике — осознанный
       компромисс данного проекта: приложение стартует без ручного шага
       с миграциями, а CREATE TABLE IF NOT EXISTS делает вызов
       идемпотентным. Плата — побочный эффект :func: app.create_app
       (создание файла БД уже при импорте run.py). Для полноценного
       сервиса инициализацию стоит вынести в отдельную CLI-команду или
       миграции.

    :param app: экземпляр приложения.
    :type app: flask.Flask
    :returns: None
    :rtype: None
    """
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
