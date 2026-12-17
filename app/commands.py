"""CLI-команды приложения."""

import click
from flask import Flask

from .repository import count_users, seed_users

SEED_USERS: tuple[tuple[str, str], ...] = (
    ("Иван Петров", "ivan.petrov@example.com"),
    ("Мария Смирнова", "maria.smirnova@example.com"),
    ("Алексей Кузнецов", "alexey.kuznetsov@example.com"),
    ("Анна Волкова", "anna.volkova@example.com"),
    ("Дмитрий Соколов", "dmitry.sokolov@example.com"),
    ("Екатерина Морозова", "ekaterina.morozova@example.com"),
    ("Сергей Лебедев", "sergey.lebedev@example.com"),
    ("Ольга Новикова", "olga.novikova@example.com"),
)


def seed_db_command() -> None:
    """Наполнить базу демонстрационными пользователями.

    Выводит количество добавленных записей и общее число пользователей
    в базе.

    :returns: None
    :rtype: None
    """
    inserted = seed_users(SEED_USERS)
    total = count_users()
    click.echo(f"Добавлено пользователей: {inserted}. Всего в базе: {total}.")


def init_app(app: Flask) -> None:
    """Зарегистрировать CLI-команды.

    :param app: экземпляр приложения.
    :type app: flask.Flask
    :returns: None
    :rtype: None
    """
    app.cli.command("seed-db")(seed_db_command)
