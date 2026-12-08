# Edu Platform API

REST API образовательной платформы на Django 6 + DRF: курсы, уроки, задания,
экзамены с вопросами и ответами, отзывы, корзина, сертификаты, чат (модели).

## Стек

- Django 6, Django REST Framework, SimpleJWT (аутентификация)
- django-filter (фильтры), django-modeltranslation (ru/en)
- django-allauth (GitHub/Google — требует настройки провайдеров)
- drf-spectacular (OpenAPI/Swagger), django-cors-headers
- SQLite (dev) / PostgreSQL (prod через env), whitenoise (статика)
- pytest + pytest-django

## Быстрый старт

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env   # и задайте свой SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- API: http://127.0.0.1:8000/
- Swagger: http://127.0.0.1:8000/api/docs/
- Схема OpenAPI: http://127.0.0.1:8000/api/schema/
- Админка: http://127.0.0.1:8000/admin/

## Аутентификация и роли

JWT: `POST /login/` → `{access, refresh}`. Заголовок: `Authorization: Bearer <access>`.

- `POST /register/` — студент (роль выставляется сервером, выдать себе Admin нельзя)
- `POST /register/student/` — студент + профиль Student
- `POST /register/teacher/` — учитель + профиль Teacher
- `POST /logout/` — blacklist refresh-токена

## Основные эндпоинты

- `GET /courses/` — каталог (фильтры: `min_price`, `max_price`, `category_name`, `level`, `search`, `ordering`)
- `POST /courses/create/` — создать курс (только учитель)
- `PUT/PATCH /courses/<id>/update/`, `DELETE /courses/<id>/delete/` — только владелец курса
- `/lessons/`, `/assignments/`, `/exams/`, `/questions/`, `/answers/` — CRUD аналогично,
  управлять может только учитель-владелец курса
- `/reviews/` — отзывы (создание только студентом, править — только свой)
- `/cart/`, `/cart-items/` — корзина только текущего студента
- `/certificates/` — только свои сертификаты
- `/admin/` — админка

Списки пагинированы (`?page=2`), 20 записей на страницу.

## Тесты

```powershell
python -m pytest
```

27 тестов: регистрация/логин, права владельца, CRUD, корзина, отзывы, сертификаты.

## Продакшен

1. В `.env`: `DEBUG=False`, задайте `SECRET_KEY`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`.
2. PostgreSQL: раскомментируйте `DB_*` переменные в `.env` (`DB_ENGINE=postgresql`).
3. Соберите статику и запустите:

```bash
python manage.py migrate
python manage.py collectstatic --noinput
gunicorn edu.wsgi:application --bind 0.0.0.0:8000
```

Для медиа-файлов (аватары, видео сообщений) на проде подключите S3/объектное
хранилище — локальный диск не масштабируется на несколько инстансов.

## Статус

Готовы базовые сущности, права, тесты, Swagger, CORS и прод-конфиг.
В планах: чат на WebSocket (Django Channels) — модели `Chat`/`Message` уже есть.
