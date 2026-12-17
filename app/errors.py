"""Единый формат JSON-ошибок для API."""

from typing import Any

from flask import Flask, Response, jsonify
from werkzeug.exceptions import HTTPException

_HTTP_ERROR_MESSAGES: dict[int, tuple[str, str]] = {
    400: ("bad_request", "Некорректный запрос"),
    404: ("not_found", "Ресурс не найден"),
    405: (
        "method_not_allowed",
        "Метод не поддерживается для этого ресурса",
    ),
    413: ("payload_too_large", "Тело запроса слишком большое"),
    415: (
        "unsupported_media_type",
        "Ожидается заголовок Content-Type: application/json",
    ),
}

_INTERNAL_ERROR_CODE = "internal_error"
_INTERNAL_ERROR_MESSAGE = "Внутренняя ошибка сервера"


def json_error(code: str, message: str, status: int, **extra: Any) -> Response:
    """Собрать JSON-ответ об ошибке.

    Тело ответа имеет вид {"error": code, "message": message, ...extra}.

    :param code: машиночитаемый код ошибки (например, "user_not_found").
    :type code: str
    :param message: человекочитаемое сообщение для пользователя.
    :type message: str
    :param status: HTTP-статус ответа.
    :type status: int
    :param extra: дополнительные поля тела ответа (например, fields).
    :type extra: Any
    :returns: JSON-ответ с заданным статусом.
    :rtype: flask.Response
    """
    payload: dict[str, Any] = {"error": code, "message": message}
    payload.update(extra)
    response = jsonify(payload)
    response.status_code = status
    return response


def register_error_handlers(app: Flask) -> None:
    """Зарегистрировать обработчики HTTP- и необработанных ошибок.

    :param app: экземпляр приложения.
    :type app: flask.Flask
    :returns: None
    :rtype: None
    """

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException) -> Response:
        """Преобразовать :class: HTTPException в JSON-ответ.

        Для статусов 5xx возвращается internal_error; для остальных
        используется таблица _HTTP_ERROR_MESSAGES. Служебные заголовки
        (например, Allow для 405) сохраняются.

        :param error: перехваченное HTTP-исключение.
        :type error: werkzeug.exceptions.HTTPException
        :returns: JSON-ответ с соответствующим статусом.
        :rtype: flask.Response
        """
        status = error.code or 500
        if status >= 500:
            app.logger.error("HTTP %s: %s", status, error.description)
            code, message = _INTERNAL_ERROR_CODE, _INTERNAL_ERROR_MESSAGE
        else:
            code, message = _HTTP_ERROR_MESSAGES.get(
                status, ("http_error", error.description or "Ошибка запроса")
            )
        response = json_error(code, message, status)
        for header, value in error.get_headers():
            if header.lower() not in {"content-type", "content-length"}:
                response.headers[header] = value
        return response

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception) -> Response:
        """Обработать неожиданное исключение.

        В тестовом режиме (:attr: flask.Flask.testing) исключение
        пробрасывается дальше, чтобы баг не маскировался под ожидаемый 500.
        В остальных случаях ошибка логируется и возвращается JSON-ответ 500.

        :param error: необработанное исключение.
        :type error: Exception
        :returns: JSON-ответ 500 в рабочем режиме.
        :rtype: flask.Response
        :raises Exception: исходное исключение, если app.testing
            истинно.
        """
        if app.testing:
            raise error
        app.logger.exception("Необработанная ошибка: %s", error)
        return json_error(_INTERNAL_ERROR_CODE, _INTERNAL_ERROR_MESSAGE, 500)
