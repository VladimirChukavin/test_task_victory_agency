"""HTTP-маршруты приложения."""

from typing import Any

from flask import Blueprint, Response, jsonify, render_template, request, url_for
from werkzeug.exceptions import BadRequest

from . import repository
from .errors import json_error
from .repository import EmailTakenError
from .validators import validate_user_payload

bp = Blueprint("main", __name__)


@bp.get("/")
def index() -> str:
    """HTML-страница со списком пользователей.

    :returns: отрендеренный шаблон index.html.
    :rtype: str
    """
    return render_template("index.html")


@bp.get("/users")
def users_list() -> Response:
    """Вернуть список всех пользователей.

    :returns: JSON-массив пользователей.
    :rtype: flask.Response
    """
    return jsonify(repository.list_users())


@bp.get("/users/<int:user_id>")
def user_detail(user_id: int) -> Response:
    """Вернуть пользователя по id или 404.

    :param user_id: идентификатор пользователя из пути запроса.
    :type user_id: int
    :returns: JSON-объект пользователя либо JSON-ошибка user_not_found
        со статусом 404.
    :rtype: flask.Response
    """
    user = repository.get_user(user_id)
    if user is None:
        return json_error(
            "user_not_found",
            f"Пользователь с id={user_id} не найден",
            404,
        )
    return jsonify(user)


@bp.post("/users")
def user_create() -> Response:
    """Создать пользователя из JSON-тела запроса.

    Ожидает Content-Type: application/json и JSON-объект с полями
    name и email. При успехе возвращает 201, созданный объект и
    заголовок Location.

    :returns: JSON-ответ: 201 с пользователем либо ошибка 400/409/413/415.
    :rtype: flask.Response
    """
    if not request.is_json:
        return json_error(
            "unsupported_media_type",
            "Ожидается заголовок Content-Type: application/json",
            415,
        )

    try:
        payload: Any = request.get_json(silent=False)
    except BadRequest:
        return json_error(
            "invalid_json", "Тело запроса должно быть корректным JSON", 400
        )

    data, errors = validate_user_payload(payload)
    if errors or data is None:
        return json_error("validation_error", "Некорректные данные", 400, fields=errors)

    try:
        user = repository.create_user(data["name"], data["email"])
    except EmailTakenError:
        return json_error(
            "email_taken",
            "Пользователь с таким email уже существует",
            409,
            fields={"email": "Этот email уже используется"},
        )

    response = jsonify(user)
    response.status_code = 201
    response.headers["Location"] = url_for("main.user_detail", user_id=user["id"])
    return response
