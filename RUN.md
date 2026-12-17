# Инструкция по запуску

Рекомендуемый способ — Docker Compose: он поднимает PostgreSQL, Redis, MinIO, веб-приложение и Celery-воркеры.

## 0. Требования

- Docker 24+ и Docker Compose v2
- 4 ГБ свободной оперативной памяти (TensorFlow) и около 10 ГБ на диске
- Свободные порты: 5001 (сайт), 5432 (PostgreSQL), 6379, 9000/9001 (MinIO)

## 1. Настройка окружения

```bash
cp .env.example .env
```

Откройте `.env` и приведите значения к виду (имя хоста БД внутри Docker — `db`, а не `localhost`; пароль в `POSTGRES_PASSWORD` и в `DATABASE_URL` должен совпадать):

```env
SECRET_KEY=любая-длинная-случайная-строка
JWT_SECRET_KEY=другая-длинная-случайная-строка

POSTGRES_USER=postgres
POSTGRES_PASSWORD=12345
POSTGRES_DB=myapp
DATABASE_URL=postgresql://postgres:12345@db:5432/myapp
```

Необязательные ключи (без них соответствующие функции не работают, остальное — работает): `OPENAI_API_KEY`, `TELEGRAM_BOT_TOKEN`, настройки почты `MAIL_*`.

## 2. База данных

Запустите только БД и загрузите структуру и тестовые данные:

```bash
docker compose up -d db

docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1' < database/schema.sql
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1' < database/test_data.sql
```

Загружать нужно в **пустую** базу. Чтобы начать заново:

```bash
docker compose down -v
docker compose up -d db
```

и повторить две команды загрузки.

## 3. Запуск приложения

```bash
docker compose up -d --build
docker compose exec web flask db stamp head
```

Первая сборка занимает 10–20 минут (скачиваются TensorFlow и GDAL). Вторая команда помечает БД как актуальную для Alembic, чтобы `flask db upgrade` не пытался создать уже существующие таблицы.

Проверка:

```bash
docker compose ps
docker compose logs -f web
```

## 4. Адреса

| Что | Адрес |
|---|---|
| Сайт | http://localhost:5001 |
| Вход | http://localhost:5001/login |
| Панель администратора | http://localhost:5001/admin/dashboard |
| Swagger (API) | http://localhost:5001/api/v1/docs |
| MinIO (консоль) | http://localhost:9001 (`minioadmin` / `minioadmin`) |
| Flower (очереди Celery) | http://localhost:5555 |
| Prometheus / Grafana | http://localhost:9090 / http://localhost:3000 |

## 5. Вход с тестовыми данными

Пароль у всех — `Test1234`.

| Роль | Логин | Куда попадёте |
|---|---|---|
| Клиент | `angelina@demo.local` или `ангелина` | главная клиента, «Мои заявки» |
| Эксперт | `expert@demo.local` или `expert` | панель эксперта, финансы (28 Br) |
| Администратор | `admin@demo.local` или `angeellya` | панель администратора |
| Клиент без заявок | `client2@demo.local` | — |

Что проверить за пять минут:

1. Клиент: «Мои заявки» → заявка №2 → диагноз «Фитофтороз» и трекер на 11.11.2026; кнопка «Скачать отчёт (PDF)».
2. Эксперт: «Финансы» → доступно 28 Br; чат по заявке №2.
3. Администратор: «Главная» (4 пользователя, выручка 40 Br), «Пользователи» (поиск, фильтры, сортировка по заголовкам), «ML».

## 6. Запуск без пустой базы (через миграции)

Если нужна пустая структура без тестовых данных, пропустите `test_data.sql`. Структуру можно также создать миграциями вместо `schema.sql`:

```bash
docker compose up -d --build
docker compose exec web flask db upgrade
```

Для демонстрации надёжнее вариант из раздела 2 — `schema.sql` выгружен из актуальных моделей.

## 7. Тесты

Автотесты работают на отдельной базе PostgreSQL и сами создают и удаляют таблицы — не указывайте рабочую базу.

```bash
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -c "CREATE DATABASE myapp_test"'
docker compose exec -e TEST_DATABASE_URL=postgresql://postgres:12345@db:5432/myapp_test web pytest test -v
```

Без `TEST_DATABASE_URL` тесты пропускаются.

## 8. Запуск без Docker (для разработки)

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # DATABASE_URL укажите на localhost
createdb -U postgres myapp
psql -U postgres -d myapp -v ON_ERROR_STOP=1 -f database/schema.sql
psql -U postgres -d myapp -v ON_ERROR_STOP=1 -f database/test_data.sql
flask --app main db stamp head
python main.py                  # http://localhost:8080
```

Для `rasterio` в системе нужна библиотека GDAL (`libgdal-dev`). Redis и MinIO нужны для очередей и загрузки фото: поднимите их командой `docker compose up -d redis minio` и задайте `REDIS_URL`, `CELERY_BROKER_URL`, `S3_ENDPOINT_URL=http://localhost:9000`.

## 9. Остановка

```bash
docker compose down        # остановить, данные сохранятся
docker compose down -v     # остановить и удалить данные (БД, MinIO, Redis)
```

## Возможные проблемы

| Симптом | Причина и решение |
|---|---|
| `password authentication failed` | пароль в `DATABASE_URL` не совпадает с `POSTGRES_PASSWORD`; после смены пароля пересоздайте том: `docker compose down -v` |
| `relation "users" does not exist` | схема не загружена: выполните раздел 2 |
| `type "user_role_enum" already exists` | `schema.sql` загружен в непустую базу — пересоздайте её |
| Сайт открывается, но вход не работает | не задан `JWT_SECRET_KEY` в `.env` |
| Контейнер `web` падает по памяти | выделите Docker не менее 4 ГБ оперативной памяти |
| Фото не загружаются | не запущен `minio` или бакет `plant-uploads` не создан (`docker compose up -d minio minio_init`) |
