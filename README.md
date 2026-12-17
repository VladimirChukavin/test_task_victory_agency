# Тестовое задание для стажеров Агентство Победа

Тестовое веб-приложение: Flask + SQLite на бэкенде, vanilla JS + Bootstrap на фронтенде.
Список пользователей, карточка пользователя в модальном окне и добавление через Fetch API
без перезагрузки страницы.

## Ссылка на репозиторий

https://github.com/VladimirChukavin/test_task_victory_agency

## Команда запуска

Требуется Python 3.11+ (проверено на 3.14) и доступ в интернет (Bootstrap подключается с CDN).
Минимум 3.11 нужен из-за `sqlite3.Error.sqlite_errorname`.

```bash
# 1. Виртуальное окружение
python -m venv .venv

# Windows (Git Bash / PowerShell)
source .venv/Scripts/activate

# Linux / macOS
source .venv/bin/activate

# 2. Зависимости (для запуска достаточно Flask)
pip install -r requirements.txt

# 3. Демо-данные (идемпотентно, можно запускать повторно)
flask --app run seed-db

# 4. Запуск
python run.py
```

Приложение откроется по адресу **http://127.0.0.1:5000/**.

Порт, хост и путь к БД можно переопределить переменными окружения:

```bash
PORT=5001 python run.py
DATABASE_PATH=/path/to/users.db python run.py
```

`DATABASE_PATH` читается в `create_app()` (`Config.from_env()`); переданный
в `create_app` словарь конфигурации имеет приоритет над переменными окружения.

## API

Все ответы — `application/json; charset=utf-8`. Ошибки имеют единый вид:

```json
{
  "error": "user_not_found",
  "message": "Пользователь с id=42 не найден"
}
```

| Метод  | Путь          | Успех                                     | Ошибки                                                                                                               |
|--------|---------------|-------------------------------------------|----------------------------------------------------------------------------------------------------------------------|
| `GET`  | `/users`      | `200`, массив `[{"id", "name", "email"}]` | `500`                                                                                                                |
| `GET`  | `/users/<id>` | `200`, объект пользователя                | `404 user_not_found`                                                                                                 |
| `POST` | `/users`      | `201` + объект, заголовок `Location`      | `400 invalid_json`, `400 validation_error`, `409 email_taken`, `413 payload_too_large`, `415 unsupported_media_type` |
| `GET`  | `/`           | `200`, HTML-страница                      | —                                                                                                                    |

Пример создания пользователя:

```bash
curl -i -X POST http://127.0.0.1:5000/users \
  -H 'Content-Type: application/json' \
  --data-binary '{"name":"Иван Петров","email":"ivan@example.com"}'
```

Правила валидации: `name` — от 1 до 100 символов после `strip()`, без управляющих,
bidi- и невидимых разделительных символов; `email` — простой формат `user@domain.com`,
до 254 символов, приводится к нижнему регистру, уникален без учёта регистра (`409`
при повторе). Проверка email намеренно упрощённая (не полный RFC 5322): например,
`a..b@c.d` пройдёт. Тело запроса ограничено 16 КБ (`MAX_CONTENT_LENGTH`).
Фронтенд дополнительно проверяет формат средствами HTML5 (`type="email"`), которые
мягче сервера: например, `user@localhost` браузер пропустит, а сервер вернёт `400`
с ошибкой поля. Источник истины — серверная валидация.

Синтаксически битый JSON и пустое тело возвращают `400 invalid_json`; валидный JSON
не-объект (`null`, `[]`, `42`, `"string"`) — `400 validation_error` с полем `payload`.

## Структура проекта

```
test_task_victory_agency/
├── app/
│   ├── __init__.py      # фабрика create_app()
│   ├── config.py        # конфигурация (путь к БД, лимит тела, env в create_app)
│   ├── db.py            # соединение SQLite, инициализация схемы
│   ├── schema.sql       # DDL таблицы users
│   ├── repository.py    # SQL-запросы (list/get/create/seed)
│   ├── validators.py    # валидация входных данных
│   ├── errors.py        # единый JSON-формат ошибок
│   ├── commands.py      # CLI-команда seed-db
│   ├── routes.py        # blueprint: /, /users, /users/<id>
│   ├── templates/       # index.html
│   └── static/          # css/style.css, js/{constants,api,ui,app}.js
├── run.py               # точка входа
└── requirements.txt     # runtime-зависимости (Flask)
```

## Принятые решения

- **SQLite через stdlib `sqlite3`.** Для трёх эндпоинтов ORM избыточна. Все запросы
  параметризованы, соединение живёт один запрос (`flask.g` + `teardown_appcontext`).
- **Валидация на двух уровнях.** Приложение отдаёт понятные `400`, схема дублирует
  ограничения через `CHECK` и `UNIQUE COLLATE NOCASE` (defense in depth).
- **Единый формат ошибок.** `400/404/405/409/413/415/500` возвращают JSON, а не HTML
  страницу отладчика. При `TESTING=True` необработанные исключения пробрасываются
  наружу, чтобы баг в коде не маскировался под «ожидаемый 500».
- **Схема создаётся в `create_app()`.** Осознанный компромисс тестового проекта:
  запуск без ручных шагов и миграций. Плата — побочный эффект фабрики (создание
  файла БД уже при импорте `run.py`); для сервиса инициализацию вынесли в CLI.
- **Ограничения `UNIQUE COLLATE NOCASE`.** SQLite сравнивает без учёта регистра
  только ASCII; для кириллицы уникальность обеспечивает `lower()` в валидаторе,
  а `COLLATE NOCASE` остаётся страховкой на уровне схемы для латиницы.
- **Фронтенд без сборщиков.** Нативные ES-модули (`constants.js`, `api.js`, `ui.js`,
  `app.js`), подключаемые через `<script type="module">`: константы, HTTP-слой,
  рендеринг и контроллер разделены без webpack/Vite. `fetch`, DOM API и `textContent`
  вместо `innerHTML` с данными из БД (защита от XSS), состояния загрузки/пустоты/ошибки,
  блокировка кнопки на время запроса.
- **Bootstrap с CDN.** Для полностью офлайн-режима достаточно положить
  `bootstrap.min.css` и `bootstrap.bundle.min.js` в `app/static/vendor/` и заменить
  ссылки в `index.html`.
