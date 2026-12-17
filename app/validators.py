"""Валидация входных данных пользователя."""

import re
from typing import Any

NAME_MAX_LENGTH = 100
EMAIL_MAX_LENGTH = 254

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_CONTROL_CHARS = re.compile(
    r"[\x00-\x1f\x7f-\x9f\u200b\u202a-\u202e\u2066-\u2069\ufeff]"
)

FieldErrors = dict[str, str]


def validate_user_payload(
    payload: Any,
) -> tuple[dict[str, str] | None, FieldErrors]:
    """Проверить тело запроса POST /users.

    :param payload: разобранное JSON-тело запроса.
    :type payload: Any
    :returns: кортеж (clean_data, errors). Если ошибок нет, errors
        пуст, а clean_data содержит нормализованные name и email
        (email приведён к нижнему регистру, поля обрезаны от пробелов).
        Иначе clean_data равен None.
    :rtype: tuple[dict[str, str] | None, FieldErrors]
    """
    if not isinstance(payload, dict):
        return None, {"payload": "Тело запроса должно быть JSON-объектом"}

    errors: FieldErrors = {}
    name = _validate_name(payload.get("name"), has_key="name" in payload, errors=errors)
    email = _validate_email(
        payload.get("email"), has_key="email" in payload, errors=errors
    )

    if errors or name is None or email is None:
        return None, errors
    return {"name": name, "email": email}, {}


def _validate_name(value: Any, *, has_key: bool, errors: FieldErrors) -> str | None:
    """Проверить имя и записать ошибку в errors.

    :param value: исходное значение поля name.
    :type value: Any
    :param has_key: присутствует ли ключ name в теле запроса.
    :type has_key: bool
    :param errors: словарь ошибок по полям; дополняется при неудаче.
    :type errors: FieldErrors
    :returns: нормализованное имя (без крайних пробелов) или None.
    :rtype: str | None
    """
    if not has_key or value is None:
        errors["name"] = "Укажите имя"
        return None
    if not isinstance(value, str):
        errors["name"] = "Имя должно быть строкой"
        return None

    name = value.strip()
    if not name:
        errors["name"] = "Имя не может быть пустым"
        return None
    if len(name) > NAME_MAX_LENGTH:
        errors["name"] = f"Имя не должно превышать {NAME_MAX_LENGTH} символов"
        return None
    if _CONTROL_CHARS.search(name):
        errors["name"] = "Имя содержит недопустимые символы"
        return None
    return name


def _validate_email(value: Any, *, has_key: bool, errors: FieldErrors) -> str | None:
    """Проверить email и записать ошибку в errors.

    :param value: исходное значение поля email.
    :type value: Any
    :param has_key: присутствует ли ключ email в теле запроса.
    :type has_key: bool
    :param errors: словарь ошибок по полям; дополняется при неудаче.
    :type errors: FieldErrors
    :returns: нормализованный email (strip и нижний регистр) или None.
    :rtype: str | None
    """
    if not has_key or value is None:
        errors["email"] = "Укажите email"
        return None
    if not isinstance(value, str):
        errors["email"] = "Email должен быть строкой"
        return None

    email = value.strip().lower()
    if not email:
        errors["email"] = "Email не может быть пустым"
        return None
    if len(email) > EMAIL_MAX_LENGTH:
        errors["email"] = f"Email не должен превышать {EMAIL_MAX_LENGTH} символов"
        return None
    if _CONTROL_CHARS.search(email) or not _EMAIL_PATTERN.fullmatch(email):
        errors["email"] = "Некорректный email"
        return None
    return email
