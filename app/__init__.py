"""Фабрика Flask-приложения."""

from collections.abc import Mapping
from typing import Any

from flask import Flask, Response

from . import commands, db, errors
from .config import Config
from .routes import bp as main_bp


def create_app(
    config: Mapping[str, Any] | type[Config] | None = None,
) -> Flask:
    """Создать и сконфигурировать экземпляр приложения.

    Приоритет источников конфигурации: переданный config > переменные
    окружения > значения :class: app.config.Config по умолчанию.

    :param config: словарь переопределений или класс конфигурации.
    :type config: collections.abc.Mapping[str, Any] | type[Config] | None
    :returns: сконфигурированный экземпляр Flask-приложения.
    :rtype: flask.Flask
    """
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.from_mapping(Config.from_env())
    if config is not None:
        if isinstance(config, Mapping):
            app.config.from_mapping(config)
        else:
            app.config.from_object(config)

    app.json.ensure_ascii = False
    app.json.sort_keys = False

    db.init_app(app)
    commands.init_app(app)
    errors.register_error_handlers(app)
    app.register_blueprint(main_bp)

    @app.after_request
    def ensure_json_charset(response: Response) -> Response:
        """Явно указать UTF-8 для всех JSON-ответов.

        :param response: ответ, формируемый после обработки запроса.
        :type response: flask.Response
        :returns: тот же ответ; для JSON исправлен Content-Type на
            application/json; charset=utf-8.
        :rtype: flask.Response
        """
        if response.mimetype == "application/json":
            response.content_type = "application/json; charset=utf-8"
        return response

    return app
