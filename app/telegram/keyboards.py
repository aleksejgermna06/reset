def main_keyboard():
    """Главное меню - красивое и функциональное"""
    return {
        "keyboard": [
            [
                {"text": "📋 Мои заявки"},
                {"text": "💰 Баланс"}
            ],
            [
                {"text": "👤 Профиль"},
                {"text": "🔔 Уведомления"}
            ],
            [
                {"text": "❓ Помощь"},
                {"text": "⚙️ Настройки"}
            ]
        ],
        "resize_keyboard": True,
        "input_field_placeholder": "Выберите действие...",
        "one_time_keyboard": False
    }


def settings_keyboard():
    """Красивое меню настроек"""
    return {
        "keyboard": [
            [
                {"text": "🔔 Уведомления"},
                {"text": "🔊 Голос"}
            ],
            [
                {"text": "🌐 Язык"},
                {"text": "🕐 Часовой пояс"}
            ],
            [
                {"text": "💬 Чаты"},
                {"text": "📊 Статистика"}
            ],
            [
                {"text": "🔙 Назад в меню"}
            ]
        ],
        "resize_keyboard": True,
        "input_field_placeholder": "Настройки бота..."
    }


def voice_settings_keyboard():
    """Настройки голосовых уведомлений"""
    return {
        "inline_keyboard": [
            [
                {"text": "🎙️ Вкл/Выкл голос", "callback_data": "toggle_voice"}
            ],
            [
                {"text": "🔇 Тихие часы", "callback_data": "toggle_quiet"}
            ],
            [
                {"text": "🌐 Сменить язык", "callback_data": "change_language"}
            ],
            [
                {"text": "⚡ Скорость речи", "callback_data": "change_speed"}
            ],
            [
                {"text": "📋 Типы уведомлений", "callback_data": "notification_types"}
            ],
            [
                {"text": "🧪 Тест голоса", "callback_data": "test_voice"}
            ],
            [
                {"text": "🔙 Назад", "callback_data": "back_to_settings"}
            ]
        ]
    }


def language_keyboard():
    """Выбор языка"""
    return {
        "inline_keyboard": [
            [
                {"text": "🇷🇺 Русский", "callback_data": "lang_ru"},
                {"text": "🇬🇧 English", "callback_data": "lang_en"}
            ],
            [
                {"text": "🇺🇿 O'zbek", "callback_data": "lang_uz"},
                {"text": "🇰🇿 Қазақша", "callback_data": "lang_kz"}
            ],
            [
                {"text": "🔙 Назад", "callback_data": "back_to_voice_settings"}
            ]
        ]
    }


def speed_keyboard():
    """Выбор скорости речи"""
    return {
        "inline_keyboard": [
            [
                {"text": "🐢 Медленно", "callback_data": "speed_slow"},
                {"text": "🐇 Нормально", "callback_data": "speed_normal"},
                {"text": "⚡ Быстро", "callback_data": "speed_fast"}
            ],
            [
                {"text": "🔙 Назад", "callback_data": "back_to_voice_settings"}
            ]
        ]
    }


def notification_types_keyboard(settings):
    """Типы уведомлений с текущим статусом"""
    status_emoji = {
        'status_change': '✅' if settings.notification_types.get('status_change', True) else '❌',
        'new_message': '✅' if settings.notification_types.get('new_message', True) else '❌',
        'payment': '✅' if settings.notification_types.get('payment', True) else '❌',
        'reminder': '✅' if settings.notification_types.get('reminder', True) else '❌',
        'promotion': '✅' if settings.notification_types.get('promotion', False) else '❌'
    }

    return {
        "inline_keyboard": [
            [
                {"text": f"{status_emoji['status_change']} Изменение статуса",
                 "callback_data": "toggle_notification_status_change"}
            ],
            [
                {"text": f"{status_emoji['new_message']} Новые сообщения",
                 "callback_data": "toggle_notification_new_message"}
            ],
            [
                {"text": f"{status_emoji['payment']} Платежи",
                 "callback_data": "toggle_notification_payment"}
            ],
            [
                {"text": f"{status_emoji['reminder']} Напоминания",
                 "callback_data": "toggle_notification_reminder"}
            ],
            [
                {"text": f"{status_emoji['promotion']} Акции и скидки",
                 "callback_data": "toggle_notification_promotion"}
            ],
            [
                {"text": "🔙 Назад", "callback_data": "back_to_voice_settings"}
            ]
        ]
    }


def requests_keyboard(requests_list):
    """Клавиатура со списком заявок (динамическая)"""
    keyboard = []

    for req in requests_list[:8]:
        status_emoji = {
            'new': '🆕',
            'expert_selected': '👨‍🔬',
            'in_progress': '🔄',
            'diagnosed': '✅',
            'closed': '📦'
        }.get(req.status, '❓')

        keyboard.append([
            {
                "text": f"{status_emoji} Заявка #{req.id}",
                "callback_data": f"request_detail_{req.id}"
            }
        ])

    keyboard.append([
        {"text": "🔄 Обновить", "callback_data": "refresh_requests"},
        {"text": "📊 Все заявки", "callback_data": "all_requests"}
    ])
    keyboard.append([
        {"text": "🔙 Назад", "callback_data": "back_to_menu"}
    ])

    return {"inline_keyboard": keyboard}


def request_detail_keyboard(request_id, status, payment_status):
    """Детальная клавиатура для заявки"""
    keyboard = []

    if status == 'new':
        keyboard.append([
            {"text": "👨‍🔬 Выбрать эксперта", "callback_data": f"choose_expert_{request_id}"}
        ])
    elif status == 'expert_selected':
        keyboard.append([
            {"text": "💬 Чат с экспертом", "callback_data": f"chat_{request_id}"}
        ])
    elif status == 'in_progress':
        keyboard.append([
            {"text": "💬 Чат", "callback_data": f"chat_{request_id}"},
            {"text": "📸 Добавить фото", "callback_data": f"add_photo_{request_id}"}
        ])
    elif status == 'diagnosed':
        keyboard.append([
            {"text": "✅ Подтвердить диагноз", "callback_data": f"confirm_diagnosis_{request_id}"}
        ])

    if payment_status in ['unpaid', 'pending']:
        keyboard.append([
            {"text": "💰 Оплатить", "callback_data": f"pay_{request_id}"}
        ])

    keyboard.append([
        {"text": "📋 История", "callback_data": f"history_{request_id}"},
        {"text": "📊 Статус", "callback_data": f"status_{request_id}"}
    ])

    keyboard.append([
        {"text": "🔙 Назад к списку", "callback_data": "back_to_requests"}
    ])

    return {"inline_keyboard": keyboard}


def chat_keyboard(request_id):
    """Клавиатура для чата с экспертом"""
    return {
        "inline_keyboard": [
            [
                {"text": "📸 Отправить фото", "callback_data": f"send_photo_{request_id}"},
                {"text": "🎙️ Голосовое", "callback_data": f"send_voice_{request_id}"}
            ],
            [
                {"text": "📋 История", "callback_data": f"chat_history_{request_id}"},
                {"text": "🚪 Закрыть чат", "callback_data": f"close_chat_{request_id}"}
            ],
            [
                {"text": "🔙 Назад", "callback_data": f"back_to_request_{request_id}"}
            ]
        ]
    }


def qr_keyboard(qr_list):
    """Клавиатура для QR-кодов"""
    keyboard = []

    for qr_id, plant_name in qr_list[:8]:
        keyboard.append([
            {"text": f"🌿 {plant_name}", "callback_data": f"view_qr_{qr_id}"}
        ])

    keyboard.append([
        {"text": "📱 Все QR-коды", "callback_data": "all_qr_codes"},
        {"text": "🔄 Обновить", "callback_data": "refresh_qr"}
    ])
    keyboard.append([
        {"text": "🔙 Назад", "callback_data": "back_to_menu"}
    ])

    return {"inline_keyboard": keyboard}


def group_chat_keyboard(request_id):
    """Клавиатура для управления групповым чатом"""
    return {
        "inline_keyboard": [
            [
                {"text": "🔗 Получить ссылку", "callback_data": f"get_invite_{request_id}"},
                {"text": "👥 Участники", "callback_data": f"members_{request_id}"}
            ],
            [
                {"text": "📊 Статистика чата", "callback_data": f"chat_stats_{request_id}"},
                {"text": "🚪 Закрыть чат", "callback_data": f"close_chat_{request_id}"}
            ],
            [
                {"text": "🔙 Назад к заявке", "callback_data": f"back_to_request_{request_id}"}
            ]
        ]
    }


def back_button():
    """Простая кнопка назад"""
    return {
        "keyboard": [
            [{"text": "🔙 Назад в меню"}]
        ],
        "resize_keyboard": True,
        "input_field_placeholder": "Нажмите кнопку..."
    }


def cancel_button():
    """Кнопка отмены"""
    return {
        "inline_keyboard": [
            [{"text": "❌ Отмена", "callback_data": "cancel"}]
        ]
    }


def confirm_keyboard(action, data):
    """Клавиатура подтверждения"""
    return {
        "inline_keyboard": [
            [
                {"text": "✅ Да, подтверждаю", "callback_data": f"confirm_{action}_{data}"},
                {"text": "❌ Нет, отмена", "callback_data": f"cancel_{action}_{data}"}
            ]
        ]
    }


def admin_keyboard():
    """Клавиатура для администратора"""
    return {
        "keyboard": [
            [
                {"text": "📊 Статистика"},
                {"text": "📦 Группы"}
            ],
            [
                {"text": "👥 Пользователи"},
                {"text": "📋 Заявки"}
            ],
            [
                {"text": "🔊 Рассылка"},
                {"text": "⚙️ Настройки"}
            ],
            [
                {"text": "🔙 Назад в меню"}
            ]
        ],
        "resize_keyboard": True,
        "input_field_placeholder": "Админ-панель..."
    }


def admin_groups_keyboard():
    """Клавиатура управления группами для админа"""
    return {
        "inline_keyboard": [
            [
                {"text": "📊 Статистика групп", "callback_data": "group_stats"},
                {"text": "🔄 Обновить пул", "callback_data": "refresh_pool"}
            ],
            [
                {"text": "📦 Создать группу", "callback_data": "create_group"},
                {"text": "🗑️ Очистить группы", "callback_data": "clear_groups"}
            ],
            [
                {"text": "🔙 Назад", "callback_data": "back_to_admin"}
            ]
        ]
    }


def moderation_keyboard():
    """Клавиатура модерации"""
    return {
        "inline_keyboard": [
            [{"text": "📊 Статистика модерации", "callback_data": "moderation_stats"}],
            [{"text": "🚫 Заблокированные пользователи", "callback_data": "blocked_users"}],
            [{"text": "📝 Логи модерации", "callback_data": "moderation_logs"}],
            [{"text": "⚙️ Управление правилами", "callback_data": "manage_rules"}],
            [{"text": "🔙 Назад", "callback_data": "back_to_admin"}]
        ]
    }