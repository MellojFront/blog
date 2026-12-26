# Personal Blog (Pet Project)

Минималистичный веб-блог на Python с использованием FastAPI, SQLite, SQLAlchemy, Alembic, Jinja2, Pico.css и HTMX.

## Стек технологий

* **Backend:** Python 3.12+, FastAPI, SQLAlchemy, Alembic, Pydantic, PyJWT, `pwdlib[argon2]`, Markdown, Bleach
* **База данных:** SQLite (`blog.db`, связь многие-ко-многим для постов и тегов)
* **Frontend:** Jinja2, Pico.css, HTMX, Vanilla JS
* **Менеджер пакетов:** `uv`

## Структура проекта

```text
blog/
├── .env                 # Локальные переменные окружения (SECRET_KEY и др.)
├── .gitignore
├── pyproject.toml
├── uv.lock
├── alembic/             # Миграции схемы БД
├── main.py              # Создание app и public_app, подключение роутеров
├── config.py            # Настройки приложения (pydantic-settings) и разрешённый HTML
├── database.py          # SQLAlchemy engine, сессии и зависимость get_db
├── models.py            # ORM-модели User, Post, Tag и PostTag
├── schemas.py           # Pydantic-схемы API (публичные и приватные)
├── templating.py        # Настройка Jinja2 и фильтров
├── utils.py             # Безопасный рендер Markdown и цвета тегов
├── services/
│   ├── auth.py          # Хеширование паролей (Argon2), выпуск и проверка JWT
│   └── tags.py          # Получение и создание тегов
├── routers/
│   ├── web/             # HTML-страницы, формы и preview
│   │   ├── web.py
│   │   ├── posts.py
│   │   └── users.py
│   └── public/          # Публичное JSON API (/api/v1/public)
│       ├── auth.py      # Регистрация (/register) и выдача JWT (/login)
│       ├── get_post.py
│       ├── get_all_tags.py
│       └── get_user.py  # Публичный список/профиль и защищённый /users/me
├── templates/           # Jinja2-шаблоны и компоненты
├── static/              # CSS, JavaScript и изображения
├── media/               # Загруженные изображения профиля
├── docs/                # Карта проекта и архитектурный review
└── blog.db              # Локальная база SQLite
```

## Запуск проекта

1. Перейдите в корень проекта и синхронизируйте окружение через `uv`:
```bash
uv sync
```

2. Создайте файл `.env` в корне проекта и задайте секретный ключ для подписи JWT (сгенерировать можно командой `openssl rand -hex 32`):
```env
SECRET_KEY=your_generated_secret_key
ENVIRONMENT=dev
PUBLIC_API_PREFIX=/api/v1/public
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

3. Примените миграции базы данных:
```bash
uv run alembic upgrade head
```

4. Запустите сервер разработки из корня проекта:
```bash
uv run uvicorn main:app --reload
```

После запуска веб-приложение доступно по адресу `http://127.0.0.1:8000`, а публичное JSON API — по префиксу `/api/v1/public` (документация Swagger: `/api/v1/public/docs`).

## Реализованный функционал

- [x] Полный CRUD для постов: создание, чтение, редактирование и удаление (`Create`, `Read`, `Update`, `Delete`)
- [x] Отдельная страница для каждого поста (`/posts/{post_id}`) с модальными окнами управления
- [x] Нормализованная БД для тегов (`posts`, `tags`, `post_tags`) с автоматической очисткой неиспользуемых тегов и миграциями через Alembic
- [x] Интерактивный ввод тегов-капсул с автогенерацией цвета и подсказками существующих тегов
- [x] Редактор текста в стиле Obsidian с панелью быстрых кнопок, горячими клавишами и мгновенным предпросмотром
- [x] Безопасный парсинг Markdown и разрешённых HTML-тегов (`markdown` + `bleach`)
- [x] Фильтрация постов по тегам и поиск по заголовку/тексту
- [x] Правый сайдбар с облаком тегов и главная страница с блоками «Свежее» и «Сейчас (Now)»
- [x] Переключение светлой и тёмной темы с сохранением выбора в `localStorage`
- [x] Аутентификация на базе OAuth2 Bearer и JWT (`pyjwt`) с хешированием паролей Argon2 (`pwdlib[argon2]`) и защитой от тайминговых атак (`DUMMY_HASH`) в `services/auth.py`
- [x] Ручки регистрации (`POST /api/v1/public/auth/register`) и входа (`POST /api/v1/public/auth/login`) в `routers/public/auth.py`
- [x] Защищённый эндпоинт профиля `GET /api/v1/public/users/me` через зависимость `get_current_user` (временная заглушка из `utils.py` удалена)
- [x] Разделение публичных и приватных Pydantic-схем: из публичных ответов исключены `user_id`, `email`, пароль и `hashed_password`
- [x] Проверка прав владельца (`post.user_id != current_user.id` → `403 Forbidden`) при редактировании и удалении постов в `routers/web/posts.py`
- [x] Добавить чтение access-токена из `HttpOnly`-cookie для прямой отправки HTML-форм из браузера
- [x] Реализовать refresh-токены с ротацией и выходом из сессии
- [x] Настроить rate limiting на `/api/v1/public/auth/login` и `/api/v1/public/auth/register`
- [x] Настроить production-поведение документации для `public_app` и `CORSMiddleware`


## Планы и будущие доработки

### Фронтенд
- [] Добавить страницу авторизации

### Безопасность и авторизация

### Функционал и тесты
- [ ] **Прикрепление изображений к постам:** загрузка картинок через форму (`UploadFile`), сохранение в `static/uploads/` и вставка в текст статьи или обложку поста
- [ ] Асинхронные обновления интерфейса без перезагрузки страницы через HTMX (поиск, фильтрация по тегам, предпросмотр)
- [ ] Генерация RSS-ленты (`/rss`)
- [ ] Добавить базовые автотесты Web-маршрутов и публичного API (`pytest`: регистрация, вход, `/users/me`, защита чужих постов)

### Архитектура и рефакторинг
- [ ] Валидация данных HTML-форм при создании и редактировании постов через Pydantic-модели (`Annotated[PostCreate, Form()]`)
- [ ] Унификация нейминга полей даты (`date_posted` / `data_posted`) между схемой БД, моделями и шаблонами
