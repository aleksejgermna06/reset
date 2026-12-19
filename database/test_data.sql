-- Detective for Plants — тестовые данные демонстрационного сценария
-- Сценарий: клиент создаёт заявку -> эксперт откликается -> клиент выбирает эксперта и платит ->
-- чат -> эксперт ставит диагноз -> создаётся трекер выздоровления.
-- Пароль всех тестовых учётных записей: Test1234
-- Применять после schema.sql на пустой базе:
--   psql -U postgres -d myapp -v ON_ERROR_STOP=1 -f database/test_data.sql

BEGIN;

INSERT INTO users (id, email, username, password_hash, role, is_verified, created_at, full_name, language, is_blocked, is_muted) VALUES
 (1, 'angelina@demo.by',  'ангелина',  '$2b$12$GEpPPMl15mi.r12FAuKaSuu/PtRDDvV4DxxFDLEibV/4HqtDWIFo6', 'client', true, '2026-10-26 12:00:00', 'Ангелина',            'ru', false, false),
 (2, 'expert@demo.by',    'expert',    '$2b$12$GEpPPMl15mi.r12FAuKaSuu/PtRDDvV4DxxFDLEibV/4HqtDWIFo6', 'expert', true, '2026-10-27 09:00:00', 'Эксперт-агроном',     'ru', false, false),
 (3, 'admin@demo.by',     'angeellya', '$2b$12$GEpPPMl15mi.r12FAuKaSuu/PtRDDvV4DxxFDLEibV/4HqtDWIFo6', 'admin',  true, '2026-10-25 10:00:00', 'Администратор',       'ru', false, false),
 (4, 'client2@demo.by',   'client2',   '$2b$12$GEpPPMl15mi.r12FAuKaSuu/PtRDDvV4DxxFDLEibV/4HqtDWIFo6', 'client', true, '2026-10-28 08:00:00', 'Второй клиент',      'ru', false, false);

INSERT INTO user_settings (user_id, voice_notifications, text_notifications, quiet_hours_enabled, quiet_hours_start, quiet_hours_end, voice_language, voice_speed, notification_types, created_at, updated_at)
SELECT id, false, true, false, 22, 8, 'ru', 'normal', '{}'::json, created_at, created_at FROM users;

INSERT INTO expert_applications (id, expert_id, admin_id, status, note, created_at) VALUES
 (1, 2, 3, 'approved', 'Агроном с опытом работы более 10 лет, специализация — овощные культуры и плодовые деревья.', '2026-10-27 09:05:00');

INSERT INTO expert_balances (expert_id, total_earned, available_balance, pending_balance, updated_at) VALUES
 (2, 28.00, 28.00, 0.00, '2026-10-28 14:51:00');

INSERT INTO directory_diseases (id, name, description, symptoms, treatment_general) VALUES
 (1, 'Фитофтороз',
     'Грибковое заболевание паслёновых, быстро распространяющееся при высокой влажности.',
     'Бурые пятна на листьях, белый налёт с изнанки, побурение стеблей и плодов.',
     'Удалить поражённые листья, обработать фунгицидами («Фитоспорин», «Ридомил Голд»), повторить через 7–10 дней, поливать под корень.'),
 (2, 'Мучнистая роса',
     'Грибковая болезнь, поражающая листья и побеги.',
     'Белый мучнистый налёт на листьях, скручивание и усыхание листвы.',
     'Обработать серосодержащими препаратами или биофунгицидами, проветривать посадки, не загущать.'),
 (3, 'Альтернариоз',
     'Грибковая инфекция с концентрическими пятнами на листьях.',
     'Тёмно-бурые пятна с концентрическими кольцами, жёлтый ореол, опадание листьев.',
     'Удалить заражённые части растения, обработать медьсодержащими фунгицидами, соблюдать севооборот.');

INSERT INTO requests (id, client_id, status, description, care_conditions, payment_status, created_at, updated_at) VALUES
 (1, 1, 'new',       'Листья комнатного растения желтеют по краям, прошу посмотреть.',
     '{"light": "Полутень", "watering": "Умеренный, 1 раз в неделю", "soil": "Универсальный"}', 'unpaid', '2026-10-26 12:30:00', '2026-10-26 12:30:00'),
 (2, 1, 'diagnosed', 'У моего томата появились на листьях бурые пятна, не могу понять, что с этим делать',
     '{"light": "Яркий прямой свет", "watering": "Умеренный, 1 раз в неделю", "soil": "Универсальный"}', 'paid', '2026-10-28 14:40:00', '2026-10-28 15:10:00');

INSERT INTO expert_responses (id, request_id, expert_id, cover_letter, price, status, created_at) VALUES
 (1, 2, 2, 'Я знаю, что с вашим растением, могу помочь и расписать лечение', 40.00, 'accepted', '2026-10-28 14:45:00');

INSERT INTO financial_transactions (id, request_id, user_id, expert_id, amount, expert_amount, admin_fee, transaction_type, status, payment_method, payment_id, transaction_metadata, created_at, paid_at, completed_at) VALUES
 (1, 2, 1, 2, 40.00, 28.00, 12.00, 'payment', 'completed', 'card', 'demo-payment-0001', '{}'::json, '2026-10-28 14:50:00', '2026-10-28 14:51:00', '2026-10-28 14:51:00');

INSERT INTO chat_rooms (id, request_id, client_id, expert_id, status, last_message, last_message_at, last_message_sender_id, client_unread, expert_unread, created_at, updated_at) VALUES
 (1, 2, 1, 2, 'active', 'Да конечно', '2026-10-28 14:54:30', 2, 0, 0, '2026-10-28 14:51:30', '2026-10-28 14:54:30');

INSERT INTO messages (id, room_id, sender_id, message_type, content, meta_data, reactions, is_read, is_deleted, is_edited, created_at) VALUES
 (1, 1, 1, 'text', 'Здравствуйте',                                  '{}'::json, '{}'::jsonb, true, false, false, '2026-10-28 14:52:00'),
 (2, 1, 2, 'text', 'здравствуйте',                                  '{}'::json, '{}'::jsonb, true, false, false, '2026-10-28 14:53:00'),
 (3, 1, 1, 'text', 'Можете подсказать, как мне следует лечить мое растение ?', '{}'::json, '{}'::jsonb, true, false, false, '2026-10-28 14:54:00'),
 (4, 1, 2, 'text', 'Да конечно',                                    '{}'::json, '{}'::jsonb, true, false, false, '2026-10-28 14:54:30');

INSERT INTO diagnoses (id, request_id, expert_id, plant_name, diagnosis_text, treatment_text, treatment_plan, prevention, recommendation, created_at, updated_at) VALUES
 (1, 2, 2, 'Томат', 'Фитофтороз',
  'На листьях томатов появились бурые пятна. Вероятная причина — грибковая инфекция (фитофтороз или альтернариоз), развитию которой способствует повышенная влажность и перепады температур. Без лечения болезнь быстро распространяется на стебли и плоды, что может привести к потере урожая.',
  'Удалить пораженные листья (и больные растения целиком, если поражение сильное) и сжечь их. Не оставлять в компосте. Обработать растения фунгицидами (например, бордоская жидкость, «Фитоспорин», «Ридомил Голд» — выбрать один по инструкции). Повторить обработку через 7–10 дней, чередуя препараты. Прекратить полив по листьям, поливать только под корень, лучше утром.',
  'Выбирать устойчивые к болезням сорта. Обрабатывать растения биопрепаратами (например, «Фитоспорин») в начале сезона и после дождей.',
  'При похолодании укрывать растения или использовать временные укрытия. Не загущать посадки и соблюдать севооборот.',
  '2026-10-28 15:10:00', '2026-10-28 15:10:00');

INSERT INTO recovery_trackers (id, diagnosis_id, client_id, scheduled_date, status, follow_up_photos, created_at, updated_at) VALUES
 (1, 1, 1, '2026-11-11 15:10:00', 'pending', '[]'::jsonb, '2026-10-28 15:10:00', '2026-10-28 15:10:00');

INSERT INTO notifications (to_user_id, from_user_id, message, is_read, notification_type, created_at) VALUES
 (2, NULL, 'Новая заявка #2. Требует внимания эксперта', true,  'in_app', '2026-10-28 14:40:30'),
 (1, 2,    'Эксперт откликнулся на вашу заявку #2! Стоимость: 40 Br', true, 'in_app', '2026-10-28 14:45:30'),
 (2, 1,    'Вы выбраны экспертом для заявки #2. Ожидайте оплаты от клиента', true, 'in_app', '2026-10-28 14:49:00'),
 (2, NULL, '✅ Оплата заявки #2 прошла успешно! Сумма: 40.0 Br. Вы получите 28.0 Br', false, 'in_app', '2026-10-28 14:51:00'),
 (2, 1,    'Новое сообщение от ангелина', false, 'in_app', '2026-10-28 14:54:00'),
 (1, 2,    'Диагноз по заявке #2 готов', false, 'in_app', '2026-10-28 15:10:00');

SELECT setval(pg_get_serial_sequence('users', 'id'),                  (SELECT max(id) FROM users));
SELECT setval(pg_get_serial_sequence('expert_applications', 'id'),    (SELECT max(id) FROM expert_applications));
SELECT setval(pg_get_serial_sequence('directory_diseases', 'id'),     (SELECT max(id) FROM directory_diseases));
SELECT setval(pg_get_serial_sequence('requests', 'id'),               (SELECT max(id) FROM requests));
SELECT setval(pg_get_serial_sequence('expert_responses', 'id'),       (SELECT max(id) FROM expert_responses));
SELECT setval(pg_get_serial_sequence('financial_transactions', 'id'), (SELECT max(id) FROM financial_transactions));
SELECT setval(pg_get_serial_sequence('chat_rooms', 'id'),             (SELECT max(id) FROM chat_rooms));
SELECT setval(pg_get_serial_sequence('messages', 'id'),               (SELECT max(id) FROM messages));
SELECT setval(pg_get_serial_sequence('diagnoses', 'id'),              (SELECT max(id) FROM diagnoses));
SELECT setval(pg_get_serial_sequence('recovery_trackers', 'id'),      (SELECT max(id) FROM recovery_trackers));

COMMIT;
