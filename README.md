# Detective for Plants

Платформа экспертной диагностики болезней растений: клиент отправляет фото и описание, нейросеть (TensorFlow/Keras + корректирующий слой) предлагает три вероятных диагноза, эксперт подтверждает или исправляет их, после оплаты консультации ведёт чат и выдаёт диагноз с планом лечения (PDF + QR), а система создаёт трекер выздоровления.

Стек: Flask + Flask-RESTX, PostgreSQL, Celery + Redis, MinIO (S3), TensorFlow, Socket.IO. Подробная инструкция по запуску — в [RUN.md](RUN.md).

## База данных

| Файл | Назначение |
|---|---|
| [database/schema.sql](database/schema.sql) | Структура БД: 42 таблицы, 9 типов `ENUM`, внешние ключи, индексы (PostgreSQL 14+). Выгружена командой `pg_dump --schema-only` из базы, созданной по актуальным моделям SQLAlchemy |
| [database/test_data.sql](database/test_data.sql) | Тестовые данные демонстрационного сценария (4 пользователя, 2 заявки, оплата, чат, диагноз, трекер) |

Загрузка (пустая база `myapp`):

```bash
psql -U postgres -d myapp -v ON_ERROR_STOP=1 -f database/schema.sql
psql -U postgres -d myapp -v ON_ERROR_STOP=1 -f database/test_data.sql
```

Вариант через Docker — в [RUN.md](RUN.md#2-база-данных).

### Состав схемы

| Группа | Таблицы |
|---|---|
| Пользователи | `users`, `user_settings`, `user_warnings`, `telegram_integrations`, `webhook_events` |
| Заявки и диагностика | `requests`, `request_photos`, `expert_responses`, `diagnoses`, `recovery_trackers`, `treatment_histories`, `treatment_checklists`, `directory_diseases`, `ml_training_examples` |
| Эксперты и модерация | `expert_applications`, `expert_ratings`, `complaints`, `moderation_rules`, `moderation_logs` |
| Общение | `chat_rooms`, `chat_groups`, `messages`, `notifications` |
| Финансы | `financial_transactions`, `transactions`, `expert_balances`, `withdrawal_requests`, `bonus_transactions`, `idempotency_keys` |
| Рефералы и рекомендации | `referral_profiles`, `referral_clicks`, `partner_plants`, `recommendation_feedback`, `recommendation_impressions`, `recommendation_interactions` |
| Спутник и синхронизация | `satellite_fields`, `satellite_scans`, `satellite_weather`, `satellite_reports`, `crdt_documents`, `crdt_operations` |
| Служебные | `rate_limit_logs` |

Центральная сущность — `users` (роль `client` / `expert` / `admin`). Основная цепочка связей: `users` → `requests` → `expert_responses` → `financial_transactions` → `chat_rooms` → `messages`, `requests` → `diagnoses` → `recovery_trackers`.

Для обновления выгрузки после изменения моделей:

```bash
pg_dump -U postgres -d myapp --schema-only --no-owner --no-privileges > database/schema.sql
```

### Тестовые данные

Данные повторяют демонстрационный сценарий из пояснительной записки: клиент создаёт заявку на томат с бурыми пятнами, эксперт откликается за 40 Br, клиент выбирает его и оплачивает, они переписываются в чате, эксперт ставит диагноз «Фитофтороз», создаётся трекер выздоровления на +14 дней.

Пароль всех учётных записей — `Test1234`. Вход по e-mail или имени пользователя.

| id | Имя | E-mail | Роль | Что в данных |
|---|---|---|---|---|
| 1 | `ангелина` | angelina@demo.local | клиент | заявки №1 и №2 |
| 2 | `expert` | expert@demo.local | эксперт (заявка одобрена) | отклик, чат, диагноз, баланс 28 Br |
| 3 | `angeellya` | admin@demo.local | администратор | панель `/admin/dashboard` |
| 4 | `client2` | client2@demo.local | клиент | без заявок |

Остальное содержимое:

| Сущность | Данные |
|---|---|
| Заявка №1 | статус `new`, оплата `unpaid`, 26.10.2026 |
| Заявка №2 | статус `diagnosed`, оплата `paid`, 28.10.2026: «У моего томата появились на листьях бурые пятна…», яркий прямой свет, умеренный полив, универсальный грунт |
| Отклик эксперта | 40 Br, принят |
| Платёж | 40 Br: 28 Br эксперту и 12 Br комиссия платформы (70 / 30) |
| Чат по заявке №2 | 4 сообщения |
| Диагноз | «Фитофтороз» с планом лечения, профилактикой и рекомендациями |
| Трекер выздоровления | следующий отчёт 11.11.2026 (диагноз + 14 дней) |
| Справочник болезней | фитофтороз, мучнистая роса, альтернариоз |
| Уведомления | 6 штук (по ходу сценария) |

На панели администратора после загрузки видно те же цифры, что на экранах записки: пользователей 4, экспертов 1, обращений 2, выручка 40 Br.

Фотографии заявок в тестовые данные не входят (они хранятся в MinIO), поэтому у заявок нет фото и ML-анализа.
