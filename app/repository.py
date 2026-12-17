"""Репозиторий пользователей: единственное место с SQL-запросами."""

import sqlite3
from collections.abc import Iterable
from typing import Any

from .db import get_db

User = dict[str, Any]


class EmailTakenError(Exception):
    """Email уже занят другим пользователем.

    :param email: email, вызвавший конфликт уникальности.
    :type email: str
    """


def list_users() -> list[User]:
    """Вернуть всех пользователей, упорядоченных по id.

    :returns: список словарей с ключами id, name, email.
    :rtype: list[User]
    """
    rows = get_db().execute("SELECT id, name, email FROM users ORDER BY id").fetchall()
    return [dict(row) for row in rows]


def count_users() -> int:
    """Вернуть количество пользователей в базе.

    :returns: число строк в таблице users.
    :rtype: int
    """
    row = get_db().execute("SELECT COUNT(*) FROM users").fetchone()
    return int(row[0])


def get_user(user_id: int) -> User | None:
    """Вернуть пользователя по id.

    :param user_id: идентификатор пользователя.
    :type user_id: int
    :returns: словарь с ключами id, name, email или None,
        если пользователь не найден.
    :rtype: User | None
    """
    row = (
        get_db()
        .execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,))
        .fetchone()
    )
    return dict(row) if row is not None else None


def create_user(name: str, email: str) -> User:
    """Создать пользователя и вернуть его в виде словаря.

    :param name: имя пользователя.
    :type name: str
    :param email: email пользователя (ожидается нормализованным).
    :type email: str
    :returns: созданный пользователь с ключами id, name, email.
    :rtype: User
    :raises EmailTakenError: если email уже существует (нарушение UNIQUE).
    :raises sqlite3.IntegrityError: при нарушении CHECK/NOT NULL
        (ошибка валидатора, пробрасывается как есть).
    :raises RuntimeError: если после вставки не удалось прочитать
        пользователя (неконсистентное состояние БД).
    """
    connection = get_db()
    try:
        with connection:
            cursor = connection.execute(
                "INSERT INTO users (name, email) VALUES (?, ?)",
                (name, email),
            )
            user_id = cursor.lastrowid
    except sqlite3.IntegrityError as exc:
        if exc.sqlite_errorname != "SQLITE_CONSTRAINT_UNIQUE":
            raise
        raise EmailTakenError(email) from exc

    if user_id is None:
        raise RuntimeError(f"Пользователь {email!r} не получил id после вставки")

    user = get_user(user_id)
    if user is None:
        raise RuntimeError(f"Пользователь id={user_id} не найден после вставки")
    return user


def seed_users(users: Iterable[tuple[str, str]]) -> int:
    """Идемпотентно добавить демо-пользователей.

    Пропускаются только записи с уже существующим email (сравнение без учёта
    регистра благодаря COLLATE NOCASE). Нарушения CHECK/NOT NULL
    не глушатся, а пробрасываются как :class: sqlite3.IntegrityError.

    :param users: пары (name, email) для добавления.
    :type users: collections.abc.Iterable[tuple[str, str]]
    :returns: количество фактически добавленных записей.
    :rtype: int
    :raises sqlite3.IntegrityError: при нарушении ограничений схемы, кроме
        конфликта email.
    """
    connection = get_db()
    inserted = 0
    with connection:
        for name, email in users:
            cursor = connection.execute(
                "INSERT INTO users (name, email) VALUES (?, ?) "
                "ON CONFLICT(email) DO NOTHING",
                (name, email),
            )
            inserted += cursor.rowcount
    return inserted
