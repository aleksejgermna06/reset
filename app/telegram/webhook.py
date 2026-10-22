from flask import request, jsonify, Blueprint, current_app

from app.models import ExpertResponse, User
from app.models.telegram_integrations import TelegramIntegration
from app.models.request import Request
from app import db
from datetime import datetime
import re
import requests
import uuid

from app.telegram.moderation_service import ModerationService
from app.telegram.voice_notifications import VoiceNotificationService
from app.telegram.voice_transcription import transcribe_voice

from app.telegram.keyboards import back_button, main_keyboard
from app.telegram.group_service import GroupService
from app.models.expert_response import ExpertResponse

telegram_bp = Blueprint('telegram', __name__, url_prefix='/telegram')

user_complaint_context = {}
user_qr_context = {}


def send_telegram_message(chat_id, text, reply_markup=None):
    """Отправить сообщение в Telegram"""
    token = current_app.config.get('TELEGRAM_BOT_TOKEN')
    if not token:
        return

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if reply_markup:
        payload["reply_markup"] = reply_markup

    try:
        response = requests.post(url, json=payload, timeout=10)
        return True
    except Exception as e:
        return False


def get_user(chat_id):
    """Получить пользователя по chat_id"""
    integration = TelegramIntegration.query.filter_by(chat_id=chat_id, is_active=True).first()
    return integration.user if integration else None


def get_requests_count(user_id):
    """Получить количество активных заявок"""
    return Request.query.filter_by(client_id=user_id).filter(
        Request.status.in_(['new', 'expert_selected', 'in_progress'])
    ).count()


def get_bonus_balance(user_id):
    """Получить бонусный баланс"""
    from app.referral_systems.service import ReferralService
    service = ReferralService()
    profile = service.get_or_create_profile(user_id)
    return float(profile.bonus_balance) if profile else 0


def send_welcome_message(chat_id):
    """Отправить приветственное сообщение с кнопками"""
    user = get_user(chat_id)
    if user:
        text = f"""🌿 <b>Добро пожаловать назад, {user.username}!</b>

📊 Ваша статистика:
• Активных заявок: {get_requests_count(user.id)}
• Бонусов: {get_bonus_balance(user.id)} ₽

Используйте кнопки ниже для навигации."""
    else:
        text = """🌿 <b>Добро пожаловать в Detective for Plants!</b>

Чтобы подключить уведомления:
1. Зайдите на сайт → Профиль → Telegram
2. Нажмите "Сгенерировать код"
3. Отправьте полученный код сюда"""

    send_telegram_message(chat_id, text, reply_markup=main_keyboard())


def show_my_requests(chat_id):
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "Сначала подключите аккаунт")
        return

    requests_list = Request.query.filter_by(client_id=user.id).order_by(Request.created_at.desc()).limit(10).all()

    if not requests_list:
        send_telegram_message(chat_id, "У вас пока нет заявок\n\nСоздать заявку можно на сайте",
                              reply_markup=back_button())
        return

    total_requests = len(requests_list)
    status_counts = {}
    for req in requests_list:
        status_counts[req.status] = status_counts.get(req.status, 0) + 1

    status_names = {
        'new': '🆕 Новые',
        'expert_selected': '👨‍🔬 Выбран эксперт',
        'in_progress': '🔄 В работе',
        'diagnosed': '✅ Диагноз поставлен',
        'closed': '📦 Завершены'
    }

    stats_text = "📊 <b>Сводка по заявкам</b>\n"
    for status, name in status_names.items():
        count = status_counts.get(status, 0)
        if count > 0:
            stats_text += f"   {name}: {count}\n"
    stats_text += "\n" + "─" * 20 + "\n\n"

    text = stats_text + "📋 <b>Ваши заявки</b>\n\n"

    for i, req in enumerate(requests_list):
        status_emoji = {
            'new': '🆕',
            'expert_selected': '👨‍🔬',
            'in_progress': '🔄',
            'diagnosed': '✅',
            'closed': '📦'
        }.get(req.status, '❓')

        price = '—'
        if req.status in ['expert_selected', 'in_progress']:
            accepted_response = ExpertResponse.query.filter_by(
                request_id=req.id,
                status='accepted'
            ).first()
            if accepted_response and accepted_response.price:
                price = f"{float(accepted_response.price):.0f} ₽"

        description = req.description[:60]
        if len(req.description) > 60:
            description += "..."

        date_str = req.created_at.strftime('%d.%m.%Y')

        text += f"{status_emoji} <b>Заявка #{req.id}</b>\n"
        text += f"   📝 {escapeHtml(description)}\n"
        text += f"   📅 {date_str}\n"

        if price != '—':
            text += f"   💰 {price}\n"

        if i < len(requests_list) - 1:
            text += "   ━━━━━━━━━━━━━━━━━\n"
        else:
            text += "\n"

    send_telegram_message(chat_id, text, reply_markup=back_button())


def escapeHtml(text):
    """Экранирование HTML для Telegram"""
    if not text:
        return ''
    return str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def show_balance(chat_id):
    """Показать баланс"""
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "Сначала подключите аккаунт")
        return

    text = f"""💰 <b>Ваш бонусный баланс</b>

👤 <b>Клиентский счет:</b>
• Бонусы: {get_bonus_balance(user.id)} ₽

💳 Для пополнения используйте реферальную ссылку, которую можете получить на сайте в личном кабинете"""

    send_telegram_message(chat_id, text, reply_markup=back_button())


def show_profile(chat_id):
    """Показать профиль"""
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "Сначала подключите аккаунт")
        return

    text = f"""👤 <b>Ваш профиль</b>

📝 <b>Логин:</b> {user.username}
📧 <b>Email:</b> {user.email}
👔 <b>Роль:</b> {'Эксперт' if user.role == 'expert' else 'Клиент'}
✅ <b>Верификация:</b> {'Да' if user.is_verified else 'Нет'}

<i>Полную информацию смотрите на сайте</i>"""

    send_telegram_message(chat_id, text, reply_markup=back_button())


def toggle_notifications(chat_id):
    """Вкл/Выкл уведомления"""
    integration = TelegramIntegration.query.filter_by(chat_id=chat_id).first()
    if integration:
        integration.is_active = not integration.is_active
        db.session.commit()
        status = "включены" if integration.is_active else "отключены"
        send_telegram_message(chat_id, f"Уведомления {status}", reply_markup=back_button())
    else:
        send_telegram_message(chat_id, "Сначала подключите аккаунт")


def handle_verification_code(chat_id, code):
    """Обработка кода подтверждения"""
    integration = TelegramIntegration.query.filter_by(verification_code=code, is_active=False).first()

    if integration:
        integration.chat_id = chat_id
        integration.is_active = True
        integration.verified_at = datetime.utcnow()
        integration.verification_code = None
        integration.verification_expires_at = None
        db.session.commit()

        text = f"""<b>Успешно подключено!</b>

Добро пожаловать, {integration.user.username}!

Теперь вы будете получать уведомления в Telegram.
Используйте /start для доступа к меню."""
        send_telegram_message(chat_id, text, reply_markup=main_keyboard())
    else:
        send_telegram_message(chat_id, "<b>Неверный код</b>\n\nПолучите новый код на сайте")


def show_payment_options(chat_id):
    """Показать варианты оплаты"""
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "Для начала подключите аккаунт")
        return

    from app.models.request import Request
    from app.models.expert_response import ExpertResponse

    unpaid_requests = []
    requests_list = Request.query.filter_by(client_id=user.id).all()

    for req in requests_list:
        if req.payment_status == 'unpaid' or req.payment_status == 'pending':
            accepted_response = ExpertResponse.query.filter_by(
                request_id=req.id,
                status='accepted'
            ).first()
            if accepted_response:
                unpaid_requests.append({
                    'id': req.id,
                    'description': req.description[:40],
                    'price': int(accepted_response.price) if accepted_response.price else 500
                })

    if not unpaid_requests:
        send_telegram_message(chat_id, "📭 Нет заявок, требующих оплаты")
        return

    keyboard = []
    for req in unpaid_requests:
        stars = max(1, req['price'] // 7)
        keyboard.append([{
            "text": f"📋 Заявка #{req['id']} - {req['price']} ₽ ({stars} ⭐)",
            "callback_data": f"pay_now_{req['id']}_{stars}"
        }])

    keyboard.append([{"text": "🔙 Назад в меню", "callback_data": "back_to_menu"}])

    send_telegram_message(
        chat_id,
        "💰 <b>Выберите заявку для оплаты</b>\n\n"
        "Оплата происходит через Telegram Stars — быстро и безопасно.\n\n"
        f"💡 1 звезда ≈ 7 ₽",
        reply_markup={"inline_keyboard": keyboard}
    )


def send_invoice(chat_id, request_id, amount_stars):
    """Отправить инвойс для оплаты звездами"""
    import time

    bot_token = current_app.config.get('TELEGRAM_BOT_TOKEN')
    provider_token = current_app.config.get('PROVIDER_TOKEN')
    url = f"https://api.telegram.org/bot{bot_token}/sendInvoice"

    request_obj = Request.query.get(request_id)

    title = f"🌿 Консультация по заявке #{request_id}"
    description = request_obj.description[:200] if request_obj else "Диагностика растения"

    payload = f"stars_pay_{request_id}_{int(time.time())}"

    payload_data = {
        "chat_id": chat_id,
        "title": title,
        "description": description,
        "payload": payload,
        "provider_token": provider_token,
        "currency": "XTR",
        "prices": [{"label": "Консультация", "amount": amount_stars}],
        "start_parameter": f"pay_{request_id}",
        "reply_markup": {
            "inline_keyboard": [
                [{"text": "✅ Оплатить", "pay": True}],
                [{"text": "❌ Отмена", "callback_data": f"cancel_pay_{request_id}"}]
            ]
        }
    }

    try:
        response = requests.post(url, json=payload_data)
        return response.ok
    except Exception as e:
        send_telegram_message(chat_id, "❌ Ошибка при создании платежа. Попробуйте позже.")
        return False


def handle_successful_payment(chat_id, payload, charge_id, amount_stars):
    """Обработка успешной оплаты звездами"""
    if not payload.startswith('stars_pay_'):
        return

    parts = payload.split('_')
    if len(parts) >= 3:
        request_id = parts[2]

        request = Request.query.get(request_id)
        if request:
            request.payment_status = 'paid'
            db.session.commit()

        send_telegram_message(
            chat_id,
            f"✅ <b>Оплата прошла успешно!</b>\n\n"
            f"⭐ Оплачено: {amount_stars} звезд\n"
            f"📋 Заявка #{request_id}\n\n"
            f"Эксперт уже уведомлен и скоро ответит."
        )


def download_voice_note(file_id, bot_token):
    """Скачать голосовое сообщение из Telegram"""

    url = f"https://api.telegram.org/bot{bot_token}/getFile"
    response = requests.get(url, params={"file_id": file_id})

    if response.status_code != 200:
        return None

    file_info = response.json().get("result", {})
    file_path = file_info.get("file_path")

    if not file_path:
        return None

    file_url = f"https://api.telegram.org/file/bot{bot_token}/{file_path}"
    file_response = requests.get(file_url)

    if file_response.status_code != 200:
        return None

    from app.utils.s3_storage import upload_fileobj_to_s3
    from io import BytesIO

    file_obj = BytesIO(file_response.content)
    file_obj.name = f"voice_{uuid.uuid4().hex}.ogg"
    file_obj.content_type = "audio/ogg"

    s3_url = upload_fileobj_to_s3(
        file_obj=file_obj,
        user_id=0,
        filename=file_obj.name,
        prefix="complaints"
    )

    return s3_url


def handle_voice_message(chat_id, voice, user_id):
    import os

    bot_token = current_app.config.get('TELEGRAM_BOT_TOKEN')

    voice_url = download_voice_note(voice['file_id'], bot_token)
    duration = voice.get('duration', 0)

    if not voice_url:
        send_telegram_message(chat_id, "❌ Не удалось загрузить голосовое сообщение")
        return

    transcription = None
    try:
        import tempfile
        import requests
        from urllib.parse import urlparse

        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp_file:
            tmp_path = tmp_file.name

        if voice_url.startswith('s3://'):
            from app.utils.s3_storage import s3_settings
            cfg = s3_settings()
            endpoint = cfg.get('endpoint_url', 'http://minio:9000')
            bucket = cfg.get('bucket', 'plant-uploads')
            key = voice_url.replace(f"s3://{bucket}/", '')
            http_url = f"{endpoint}/{bucket}/{key}"

            if 'localhost' in http_url:
                http_url = http_url.replace('localhost', 'minio')

            response = requests.get(http_url)
        else:
            response = requests.get(voice_url)

        if response.status_code == 200:
            with open(tmp_path, 'wb') as f:
                f.write(response.content)

            transcription = transcribe_voice(tmp_path)
        else:
            transcription = "Не удалось загрузить файл"

        os.unlink(tmp_path)

    except Exception as e:
        import traceback
        traceback.print_exc()
        transcription = f"Ошибка: {str(e)[:100]}"

    from app.telegram.service_complaints import ComplaintService

    try:
        complaint = ComplaintService.create_complaint(
            user_id=user_id,
            complaint_type='voice_complaint',
            voice_note_url=voice_url,
            voice_note_duration=duration,
            transcription=transcription
        )

        response = f"✅ <b>Жалоба принята!</b>\n\n"
        response += f"📋 Номер: #{complaint['id']}\n"
        response += f"🎙️ Длительность: {duration} сек\n"

        if transcription and not transcription.startswith('❌') and not transcription.startswith('Ошибка'):
            response += f"📝 Распознанный текст: \"{transcription[:200]}\"\n\n"
        elif transcription:
            response += f"⚠️ {transcription}\n\n"

        response += f"Модераторы свяжутся с вами при необходимости."

        send_telegram_message(chat_id, response)

    except Exception as e:
        send_telegram_message(chat_id, "❌ Ошибка при создании жалобы")


def start_complaint(chat_id):
    """Начать процесс создания жалобы"""
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "❌ Сначала подключите аккаунт")
        return

    if chat_id in user_complaint_context:
        del user_complaint_context[chat_id]

    keyboard = {
        "inline_keyboard": [
            [{"text": "👨‍🔬 На эксперта", "callback_data": "complaint_expert"}],
            [{"text": "📋 На заявку", "callback_data": "complaint_request"}],
            [{"text": "💬 На сообщение", "callback_data": "complaint_message"}],
            [{"text": "❓ Другое", "callback_data": "complaint_other"}]
        ]
    }

    send_telegram_message(
        chat_id,
        "⚠️ <b>Создание жалобы</b>\n\n"
        "Выберите тип жалобы:\n\n"
        "После выбора вы сможете отправить текстовое или голосовое сообщение.\n\n"
        "📌 <i>Голосовое сообщение будет автоматически обработано как жалоба</i>",
        reply_markup=keyboard
    )


def show_my_qr_codes(chat_id):
    """Показать список QR-кодов для выбора"""
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "Сначала подключите аккаунт")
        return

    from app.models.diagnosis import Diagnosis

    diagnoses = Diagnosis.query.join(Diagnosis.request).filter(
        Diagnosis.request.has(client_id=user.id),
        Diagnosis.qr_token.isnot(None)
    ).order_by(Diagnosis.created_at.desc()).all()

    if not diagnoses:
        send_telegram_message(
            chat_id,
            "У вас пока нет QR-кодов.\n\n"
            "Создать QR-код можно командой /qr"
        )
        return

    user_qr_context[chat_id] = {
        'step': 'select_qr_to_view',
        'qrs': [(d.id, d.plant_name or f"Растение #{d.request_id}", d.qr_token) for d in diagnoses]
    }

    keyboard = []
    for qr_id, plant_name, _ in user_qr_context[chat_id]['qrs'][:10]:
        keyboard.append([{"text": f"🌿 {plant_name}", "callback_data": f"view_qr_{qr_id}"}])

    keyboard.append([{"text": "❌ Отмена", "callback_data": "cancel_view_qr"}])

    send_telegram_message(
        chat_id,
        "📱 <b>Выберите QR-код для просмотра</b>\n\n"
        "Нажмите на растение, чтобы получить QR-код.",
        reply_markup={"inline_keyboard": keyboard}
    )


def test_voice_notification(chat_id):
    """Тест голосового уведомления"""
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "❌ Сначала подключите аккаунт")
        return

    from app.telegram.voice_notifications import VoiceNotificationService

    send_telegram_message(chat_id, "Отправляю тестовое голосовое сообщение...")

    success = VoiceNotificationService.send_voice_to_user(
        user_id=user.id,
        text="Это тестовое голосовое уведомление. Если вы это слышите, значит все работает отлично!",
        title="Тест голосовых уведомлений",
        lang='ru'
    )

    if success:
        send_telegram_message(chat_id, "✅ Тестовое голосовое отправлено!")
    else:
        send_telegram_message(chat_id, "❌ Не удалось отправить голосовое. Проверьте настройки.")


def show_all_my_qr_codes(chat_id):
    """Показать все QR-коды пользователя"""
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "❌ Сначала подключите аккаунт")
        return

    from app.models.diagnosis import Diagnosis

    diagnoses = Diagnosis.query.join(Diagnosis.request).filter(
        Diagnosis.request.has(client_id=user.id),
        Diagnosis.qr_token.isnot(None)
    ).order_by(Diagnosis.created_at.desc()).all()

    if not diagnoses:
        send_telegram_message(chat_id, "📭 У вас пока нет QR-кодов")
        return

    for d in diagnoses:
        plant_name = d.plant_name or f"Растение #{d.request_id}"
        send_qr_image(chat_id, d.qr_token, plant_name)


def handle_view_qr(chat_id, qr_id):
    """Обработка выбора конкретного QR-кода"""
    from app.models.diagnosis import Diagnosis

    diagnosis = Diagnosis.query.get(qr_id)
    if not diagnosis or not diagnosis.qr_token:
        send_telegram_message(chat_id, "QR-код не найден")
        return

    plant_name = diagnosis.plant_name or f"Растение #{diagnosis.request_id}"
    send_qr_image(chat_id, diagnosis.qr_token, plant_name)

    if chat_id in user_qr_context:
        del user_qr_context[chat_id]

def create_qr_for_diagnosis(chat_id):
    """Создать QR-код для диагноза (выбор заявки)"""
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "❌ Сначала подключите аккаунт")
        return

    from app.models.diagnosis import Diagnosis
    from app.models.request import Request

    requests_with_diagnosis = Request.query.filter_by(client_id=user.id).join(
        Diagnosis, Diagnosis.request_id == Request.id
    ).filter(Diagnosis.qr_token.is_(None)).all()

    if not requests_with_diagnosis:
        send_telegram_message(
            chat_id,
            "📭 У вас нет заявок с диагнозами.\n\nСначала дождитесь диагноза от эксперта."
        )
        return

    user_qr_context[chat_id] = {
        'step': 'select_request',
        'requests': [(r.id, r.description[:50]) for r in requests_with_diagnosis]
    }

    keyboard = []
    for req_id, desc in user_qr_context[chat_id]['requests']:
        keyboard.append([{"text": f"📋 Заявка #{req_id} - {desc}", "callback_data": f"qr_select_{req_id}"}])

    keyboard.append([{"text": "❌ Отмена", "callback_data": "cancel_qr"}])

    send_telegram_message(
        chat_id,
        "🌿 <b>Выберите заявку для создания QR-кода</b>\n\n"
        "Для какой заявки вы хотите создать QR-код для растения?",
        reply_markup={"inline_keyboard": keyboard}
    )


def process_request_selection(chat_id, request_id):
    """Обработка выбора заявки"""
    user = get_user(chat_id)
    if not user:
        return

    from app.models.diagnosis import Diagnosis

    diagnosis = Diagnosis.query.filter_by(request_id=request_id).first()

    if not diagnosis:
        send_telegram_message(chat_id, "Диагноз не найден")
        return

    user_qr_context[chat_id] = {
        'step': 'enter_plant_name',
        'diagnosis_id': diagnosis.id
    }

    send_telegram_message(
        chat_id,
        "🌿 <b>Введите имя растения</b>\n\n"
        "Например: Монстера, Фикус Бенджамина, Орхидея\n\n"
        "Это имя будет отображаться на QR-коде."
    )

def send_qr_image(chat_id, qr_token, plant_name):
    """Отправить QR-код как изображение"""
    from app.qr.service import QRCodeService
    import requests
    from io import BytesIO
    import base64

    qr_image_base64 = QRCodeService.generate_qr_image(qr_token)

    if qr_image_base64.startswith('data:image/png;base64,'):
        qr_image_base64 = qr_image_base64.split(',')[1]

    image_data = base64.b64decode(qr_image_base64)

    bot_token = current_app.config.get('TELEGRAM_BOT_TOKEN')
    url = f"https://api.telegram.org/bot{bot_token}/sendPhoto"

    files = {'photo': ('qr.png', BytesIO(image_data), 'image/png')}
    data = {
        'chat_id': chat_id,
        'caption': f"🌿 <b>QR-код для {plant_name}</b>\n\nОтсканируйте, чтобы открыть диагноз",
        'parse_mode': 'HTML'
    }

    try:
        response = requests.post(url, data=data, files=files)
        print(f"QR image sent: {response.status_code}")
    except Exception as e:
        print(f"Failed to send QR image: {e}")
        base_url = current_app.config.get('BASE_URL', 'https://your-domain.com')
        send_telegram_message(chat_id, f"🌿 <b>QR-код для {plant_name}</b>\n\n{base_url}/qr/{qr_token}")


def process_qr_plant_name(chat_id, user_id, plant_name):
    """Обработка имени растения для QR-кода"""
    from app.qr.service import QRCodeService

    context = user_qr_context.get(chat_id, {})
    diagnosis_id = context.get('diagnosis_id')

    if not diagnosis_id:
        send_telegram_message(chat_id, "❌ Сессия истекла, начните заново с /qr")
        return

    try:
        qr_data = QRCodeService.generate_qr_for_diagnosis(
            diagnosis_id=diagnosis_id,
            user_id=user_id,
            plant_name=plant_name
        )

        send_qr_image(chat_id, qr_data['qr_token'], plant_name)

        if chat_id in user_qr_context:
            del user_qr_context[chat_id]

    except Exception as e:
        send_telegram_message(chat_id, f"Ошибка: {str(e)}")


def process_complaint_text(chat_id, user_id, text):
    from app.telegram.service_complaints import ComplaintService

    complaint_context = user_complaint_context.get(chat_id, {})
    complaint_type = complaint_context.get('type', 'other')
    target_id = complaint_context.get('target_id')

    try:
        complaint = ComplaintService.create_complaint(
            user_id=user_id,
            complaint_type=complaint_type,
            target_id=target_id,
            text=text
        )

        send_telegram_message(
            chat_id,
            f"✅ <b>Жалоба принята!</b>\n\n"
            f"📋 Номер: #{complaint['id']}\n"
            f"📝 Ваше сообщение отправлено на рассмотрение.\n\n"
            f"Модераторы свяжутся с вами при необходимости."
        )

        if chat_id in user_complaint_context:
            del user_complaint_context[chat_id]

    except Exception as e:
        send_telegram_message(chat_id, "Ошибка при создании жалобы")

def start_group_chat(chat_id, request_id):
    """Создать групповой чат для заявки"""
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "❌ Сначала подключите аккаунт")
        return

    request = Request.query.get(request_id)
    if not request:
        send_telegram_message(chat_id, "❌ Заявка не найдена")
        return

    if request.client_id != user.id and user.role != 'admin':
        send_telegram_message(chat_id, "❌ У вас нет доступа к этой заявке")
        return

    existing = GroupService.get_group_by_request(request_id)
    if existing:
        invite_link = existing.invite_link or f"Группа создана, но ссылка недоступна"
        send_telegram_message(
            chat_id,
            f"💬 Чат по заявке #{request_id} уже создан!\n\n"
            f"🔗 Ссылка: {invite_link}\n"
            f"Напишите /join_{request_id} чтобы войти"
        )
        return

    response = ExpertResponse.query.filter_by(
        request_id=request_id,
        status='accepted'
    ).first()

    if not response:
        send_telegram_message(
            chat_id,
            "❌ Для этой заявки еще не выбран эксперт.\n"
            "Выберите эксперта через сайт или дождитесь ответа."
        )
        return

    group = GroupService.get_free_group()
    if not group:
        stats = GroupService.get_group_stats()
        send_telegram_message(
            chat_id,
            f"⚠️ Все группы заняты!\n\n"
            f"📊 Статистика:\n"
            f"• Всего групп: {stats['total']}\n"
            f"• Занято: {stats['occupied']}\n"
            f"• Свободно: {stats['free']}\n\n"
            f"Пожалуйста, подождите. Мы уведомим вас, когда освободится место."
        )
        return

    success = GroupService.occupy_group(
        group=group,
        request_id=request_id,
        client_id=request.client_id,
        expert_id=response.expert_id
    )

    if success:
        request.status = 'in_progress'
        db.session.commit()

        send_telegram_message(
            chat_id,
            f"✅ Групповой чат по заявке #{request_id} создан!\n\n"
            f"🔗 Ссылка: {group.invite_link or 'Группа создана'}\n\n"
            f"Эксперт уже добавлен в чат.\n"
            f"Для закрытия чата напишите /close_chat_{request_id}"
        )

        expert = User.query.get(response.expert_id)
        if expert and expert.telegram_integration and expert.telegram_integration.is_active:
            send_telegram_message(
                expert.telegram_integration.chat_id,
                f"💬 Создан чат по заявке #{request_id}\n\n"
                f"👤 Клиент: {user.username}\n"
                f"🔗 Ссылка: {group.invite_link or 'В группе'}\n\n"
                f"Перейдите в группу для общения с клиентом."
            )
    else:
        send_telegram_message(chat_id, "❌ Не удалось создать чат. Попробуйте позже.")


def close_group_chat(chat_id, request_id):
    """Закрыть групповой чат"""
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "❌ Сначала подключите аккаунт")
        return

    group = GroupService.get_group_by_request(request_id)
    if not group:
        send_telegram_message(chat_id, f"❌ Чат по заявке #{request_id} не найден")
        return

    if group.client_id != user.id and group.expert_id != user.id and user.role != 'admin':
        send_telegram_message(chat_id, "❌ У вас нет прав закрыть этот чат")
        return

    keyboard = {
        "inline_keyboard": [
            [
                {"text": "✅ Да, закрыть", "callback_data": f"confirm_close_{request_id}"},
                {"text": "❌ Отмена", "callback_data": f"cancel_close_{request_id}"}
            ]
        ]
    }

    send_telegram_message(
        chat_id,
        f"⚠️ <b>Подтверждение закрытия чата #{request_id}</b>\n\n"
        f"Вы уверены, что хотите закрыть чат?\n"
        f"После закрытия все участники будут удалены из группы.",
        reply_markup=keyboard
    )

def delete_telegram_message(chat_id, message_id):
    """Удалить сообщение в Telegram"""
    token = current_app.config.get("TELEGRAM_TOKEN")
    if not token:
        return False

    url = f"https://api.telegram.org/bot{token}/deleteMessage"
    payload = {
        "chat_id": chat_id,
        "message_id": message_id
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        return response.ok
    except Exception as e:
        print(f"Ошибка удаления сообщения: {e}")
        return False


def confirm_close_group(chat_id, request_id):
    """Подтверждение и закрытие чата"""
    group = GroupService.get_group_by_request(request_id)
    if not group:
        send_telegram_message(chat_id, f"❌ Чат не найден")
        return

    success = GroupService.close_group(group)

    if success:
        request = Request.query.get(request_id)
        if request:
            request.status = 'closed'
            db.session.commit()

        send_telegram_message(
            chat_id,
            f"✅ Чат по заявке #{request_id} закрыт.\n"
            f"Группа освобождена для других пользователей."
        )
    else:
        send_telegram_message(chat_id, "❌ Не удалось закрыть чат")


def show_group_stats(chat_id):
    """Показать статистику групп (административная функция)"""
    user = get_user(chat_id)
    # if not user or user.role != 'admin':УДАЛИТЬ ПОСЛЕ ТЕСТИРОВАНИЯ КОММЕНТАРИИ
    #     send_telegram_message(chat_id, "❌ Доступ только для администраторов")
    #     return

    stats = GroupService.get_group_stats()

    text = f"""
📊 <b>Статистика групп</b>

📦 <b>Всего групп:</b> {stats['total']}
🟢 <b>Свободно:</b> {stats['free']}
🔴 <b>Занято:</b> {stats['occupied']}
📦 <b>Закрыто:</b> {stats['closed']}

📈 <b>Загруженность:</b> {stats['usage_percent']}%
{'✅' if stats['available'] else '❌'} <b>Доступно:</b> {'Да' if stats['available'] else 'Нет'}
"""

    send_telegram_message(chat_id, text)


def process_message(chat_id, text):

    user = get_user(chat_id)
    user_id = user.id if user else None

    if text == '/start':
        send_welcome_message(chat_id)

    elif text == '/help':
        send_telegram_message(chat_id,
                              "📚 /start - Главное меню\n/status - Статус\n/disconnect - Отключить\n/complaint - Пожаловаться")

    elif text == '/status':
        if user:
            send_telegram_message(chat_id, f"✅ Подключен как {user.username}")
        else:
            send_telegram_message(chat_id, "❌ Не подключен")

    elif text == '/disconnect':
        integration = TelegramIntegration.query.filter_by(chat_id=chat_id, is_active=True).first()
        if integration:
            integration.is_active = False
            db.session.commit()
            send_telegram_message(chat_id, "🔴 Уведомления отключены")
        else:
            send_telegram_message(chat_id, "❌ Аккаунт не подключен")

    elif text == "/pay":
        show_payment_options(chat_id)

    elif text == "/complaint":
        start_complaint(chat_id)

    elif text == "/myqr":
        show_my_qr_codes(chat_id)

    elif text == "/qr":
        create_qr_for_diagnosis(chat_id)

    elif text == "/myqr_all":
        show_all_my_qr_codes(chat_id)

    elif text == "/cancel":
        if chat_id in user_qr_context:
            del user_qr_context[chat_id]
        send_telegram_message(chat_id, "Операция отменена")

    elif text == "/voice_test":
        test_voice_notification(chat_id)

    elif text == "/voice_settings":
        show_voice_settings(chat_id)

    elif text.startswith('/start_chat_'):
        request_id = int(text.split('_')[2])
        start_group_chat(chat_id, request_id)

    elif text.startswith('/close_chat_'):
        request_id = int(text.split('_')[2])
        close_group_chat(chat_id, request_id)

    elif text.startswith('/join_'):
        request_id = int(text.split('_')[1])
        group = GroupService.get_group_by_request(request_id)
        if group and group.invite_link:
            send_telegram_message(chat_id, f"🔗 Ссылка для входа в чат: {group.invite_link}")
        else:
            send_telegram_message(chat_id, f"❌ Чат по заявке #{request_id} не найден")

    elif text == '/group_stats':
        show_group_stats(chat_id)


    elif text == '/chat_id':
        chat_type = 'group'
        chat_title = 'Текущий чат'
        send_telegram_message(
            chat_id,
            f"📊 <b>Информация о чате</b>\n\n"
            f"🆔 ID: <code>{chat_id}</code>\n"
            f"📋 Тип: {chat_type}\n"
            f"📝 Название: {chat_title}\n\n"
            f"<i>Используйте этот ID для создания пула групп</i>"
        )

    elif text == '/admin':
        from app.telegram.keyboards import admin_keyboard
        user = get_user(chat_id)
        if user and user.role == 'admin':
            send_telegram_message(chat_id, "🛠️ <b>Админ-панель</b>", reply_markup=admin_keyboard())
        else:
            send_telegram_message(chat_id, "❌ Доступ запрещен")

    elif text.startswith('/block_user_'):
        if user and user.role == 'admin':
            parts = text.split('_')
            if len(parts) >= 3:
                target_id = int(parts[2])
                reason = ' '.join(parts[3:]) if len(parts) > 3 else 'Нарушение правил'
                target = User.query.get(target_id)
                if target:
                    target.is_blocked = True
                    target.block_reason = reason
                    target.blocked_at = datetime.utcnow()
                    db.session.commit()
                    send_telegram_message(chat_id, f"✅ Пользователь {target.username} заблокирован")
                else:
                    send_telegram_message(chat_id, "❌ Пользователь не найден")

    elif text.startswith('/unblock_user_'):
        if user and user.role == 'admin':
            parts = text.split('_')
            if len(parts) >= 3:
                target_id = int(parts[2])
                target = User.query.get(target_id)
                if target:
                    target.is_blocked = False
                    target.block_reason = None
                    target.blocked_at = None
                    db.session.commit()
                    send_telegram_message(chat_id, f"✅ Пользователь {target.username} разблокирован")
                else:
                    send_telegram_message(chat_id, "❌ Пользователь не найден")

    elif text == '/moderation_stats':
        if user and user.role == 'admin':
            stats = ModerationService.get_moderation_stats()
            text = f"""
    📊 <b>Статистика модерации</b>

    📋 <b>Правила:</b>
    • Всего: {stats['total_rules']}
    • Активных: {stats['active_rules']}

    📝 <b>Нарушения:</b>
    • Всего: {stats['total_logs']}
    • Предупреждений: {stats['total_warnings']}
    • Заблокировано: {stats['blocked_users']}

    📈 <b>По типам:</b>
    """
            for action, count in stats['violations'].items():
                text += f"• {action}: {count}\n"

            send_telegram_message(chat_id, text)

    elif text == '/init_rules':
        if user and user.role == 'admin':
            ModerationService.init_default_rules()
            send_telegram_message(chat_id, "✅ Правила модерации инициализированы")

    elif text == '/blocked_users':
        if user and user.role == 'admin':
            blocked = ModerationService.get_blocked_users()
            if blocked:
                text = "🚫 <b>Заблокированные пользователи</b>\n\n"
                for u in blocked:
                    text += f"👤 {u['username']} (ID: {u['id']})\n"
                    text += f"📝 Причина: {u['block_reason']}\n"
                    text += f"📅 Дата: {u['blocked_at']}\n\n"
                send_telegram_message(chat_id, text)
            else:
                send_telegram_message(chat_id, "✅ Нет заблокированных пользователей")

    elif chat_id in user_complaint_context and user_id:
        process_complaint_text(chat_id, user_id, text)

    elif text in ["📋 Мои заявки", "📋 Заявки"]:
        show_my_requests(chat_id)

    elif text in ["💰 Баланс", "💰 Мой баланс"]:
        show_balance(chat_id)

    elif text in ["👤 Профиль", "👤 Мой профиль"]:
        show_profile(chat_id)

    elif text in ["🔔 Уведомления", "🔔 Настройка уведомлений"]:
        toggle_notifications(chat_id)

    elif text in ["⚙️ Настройки", "⚙️ Все настройки"]:
        from app.telegram.keyboards import settings_keyboard
        send_telegram_message(chat_id, "⚙️ <b>Настройки</b>", reply_markup=settings_keyboard())

    elif text in ["❓ Помощь", "ℹ️ Помощь"]:
        send_telegram_message(chat_id, "❓ Используйте /help для справки. /complaint для жалобы. /pay для оплаты через телеграмм.")

    elif text in ["🔙 Назад в меню", "🔙 Назад", "◀️ Назад"]:
        send_telegram_message(chat_id, "🏠 <b>Главное меню</b>", reply_markup=main_keyboard())

    elif text in ["🔔 Вкл/Выкл уведомления"]:
        toggle_notifications(chat_id)

    elif text in ["🔊 Голосовые уведомления", "🔊 Настройки голоса"]:
        show_voice_settings(chat_id)

    elif text in ["🕐 Часовой пояс", "🕐 Часовой пояс"]:
        send_telegram_message(
            chat_id,
            "🕐 <b>Часовой пояс</b>\n\n"
            "Ваш часовой пояс: UTC+3 (Москва)\n\n"
            "Для изменения перейдите на сайт в раздел 'Настройки'."
        )
        return

    elif text in ["📊 Статистика", "📊 Статистика"]:
        show_group_stats(chat_id)
        return

    elif text in ["💬 Чаты", "💬 Чаты"]:
        try:
            user = get_user(chat_id)

            if not user:
                send_telegram_message(chat_id, "❌ Сначала подключите аккаунт")
                return

            from app.models.chat_group import ChatGroup

            active_groups = ChatGroup.query.filter(
                (ChatGroup.client_id == user.id) | (ChatGroup.expert_id == user.id),
                ChatGroup.status == 'occupied'
            ).all()

            if not active_groups:
                send_telegram_message(
                    chat_id,
                    "💬 У вас нет активных чатов.\n\n"
                    "Создайте чат через заявку: /start_chat_<ID_ЗАЯВКИ>"
                )
                return

            text = "💬 <b>Ваши активные чаты</b>\n\n"
            for group in active_groups:
                request = Request.query.get(group.request_id)
                if request:
                    role = "Клиент" if group.client_id == user.id else "Эксперт"
                    text += f"📋 Заявка #{request.id}: {request.description[:30]}...\n"
                    text += f"   👤 Роль: {role}\n"
                    text += f"   🔗 Ссылка: {group.invite_link or 'Недоступна'}\n\n"

            send_telegram_message(chat_id, text)

        except Exception as e:
            import traceback
            error_msg = f"Ошибка:\n{str(e)}\n\n{traceback.format_exc()}"
            for i in range(0, len(error_msg), 4000):
                send_telegram_message(chat_id, error_msg[i:i + 4000])

    elif re.match(r'^\d{6}$', text):
        handle_verification_code(chat_id, text)

    elif chat_id in user_qr_context:
        process_qr_plant_name(chat_id, user_id, text)

    else:
        # text = message.get('text', '').strip()################################################################################
        if text:
            user = get_user(chat_id)

            if user:
                if hasattr(user, 'is_blocked') and user.is_blocked:
                    send_telegram_message(
                        chat_id,
                        f"🚫 <b>Вы заблокированы</b>\n\n"
                        f"Причина: {user.block_reason or 'Нарушение правил'}\n"
                        f"Для разблокировки обратитесь в поддержку."
                    )
                    return jsonify({"ok": True}), 200

                result = ModerationService.check_message(text, user.id, chat_id)
                print(f"Moderation result: {result}")

                if not result['is_allowed']:
                    send_telegram_message(chat_id, result['message'])
                    return jsonify({"ok": True}), 200

                if result['action'] == 'warn' and result['message']:
                    send_telegram_message(chat_id, result['message'])

            else:
                profanity_patterns = [
                    r'ху[йеюяи]', r'пизд[аеиюя]', r'бля[дт]', r'еба[тть]',
                    r'хуйн[яю]', r'пизд[ец]'
                ]
                for pattern in profanity_patterns:
                    if re.search(pattern, text, re.IGNORECASE):
                        send_telegram_message(
                            chat_id,
                            "⚠️ <b>Сообщение заблокировано</b>\n\n"
                            "Обнаружена нецензурная лексика.\n"
                            "Пожалуйста, выражайтесь культурно."
                        )
                        return


def show_voice_settings(chat_id):
    """Показать настройки голосовых уведомлений"""
    user = get_user(chat_id)
    if not user:
        send_telegram_message(chat_id, "❌ Сначала подключите аккаунт")
        return

    from app.models.user_settings import UserSettings

    settings = UserSettings.query.filter_by(user_id=user.id).first()
    if not settings:
        settings = UserSettings(user_id=user.id)
        db.session.add(settings)
        db.session.commit()

    status = "✅ Включены" if settings.voice_notifications else "❌ Отключены"
    quiet_status = "✅ Включены" if settings.quiet_hours_enabled else "❌ Отключены"

    text = f"""
🔊 <b>Настройки голосовых уведомлений</b>

🎙️ Голосовые уведомления: {status}
🔇 Тихие часы: {quiet_status}
    {settings.quiet_hours_start}:00 - {settings.quiet_hours_end}:00
🌐 Язык: {settings.voice_language.upper()}
⚡ Скорость: {settings.voice_speed}

📋 Типы уведомлений:
{"✅" if settings.notification_types.get('status_change', True) else "❌"} Изменение статуса
{"✅" if settings.notification_types.get('new_message', True) else "❌"} Новые сообщения
{"✅" if settings.notification_types.get('payment', True) else "❌"} Платежи
{"✅" if settings.notification_types.get('reminder', True) else "❌"} Напоминания
{"✅" if settings.notification_types.get('promotion', False) else "❌"} Акции и скидки

Выберите действие:
    """

    keyboard = {
        "inline_keyboard": [
            [{"text": "🎙️ Вкл/Выкл голос", "callback_data": "toggle_voice"}],
            [{"text": "🔇 Вкл/Выкл тихие часы", "callback_data": "toggle_quiet"}],
            [{"text": "🌐 Сменить язык", "callback_data": "change_language"}],
            [{"text": "⚡ Сменить скорость", "callback_data": "change_speed"}],
            [{"text": "🔙 Назад в меню", "callback_data": "back_to_menu"}]
        ]
    }

    send_telegram_message(chat_id, text, reply_markup=keyboard)


def toggle_voice_notifications(chat_id):
    """Включить/выключить голосовые уведомления"""
    user = get_user(chat_id)
    if not user:
        return

    from app.models.user_settings import UserSettings

    settings = UserSettings.query.filter_by(user_id=user.id).first()
    if not settings:
        settings = UserSettings(user_id=user.id)
        db.session.add(settings)

    settings.voice_notifications = not settings.voice_notifications
    db.session.commit()

    status = "включены" if settings.voice_notifications else "отключены"


    if settings.voice_notifications:
        VoiceNotificationService.send_voice_to_user(
            user_id=user.id,
            text="Голосовые уведомления включены. Теперь вы будете слышать важные сообщения.",
            title="🔊 Настройки голоса"
        )

    send_telegram_message(
        chat_id,
        f"🔊 Голосовые уведомления {status}",
        reply_markup=back_button()
    )


def toggle_quiet_hours(chat_id):
    """Включить/выключить тихие часы"""
    user = get_user(chat_id)
    if not user:
        return

    from app.models.user_settings import UserSettings

    settings = UserSettings.query.filter_by(user_id=user.id).first()
    if not settings:
        settings = UserSettings(user_id=user.id)
        db.session.add(settings)

    settings.quiet_hours_enabled = not settings.quiet_hours_enabled
    db.session.commit()

    status = "включены" if settings.quiet_hours_enabled else "отключены"

    send_telegram_message(
        chat_id,
        f"Тихие часы {status}\n\n"
        f"Время: {settings.quiet_hours_start}:00 - {settings.quiet_hours_end}:00\n"
        f"В это время уведомления будут отправляться текстом.",
        reply_markup=back_button()
    )


def change_voice_language(chat_id):
    """Сменить язык голосовых уведомлений"""
    user = get_user(chat_id)
    if not user:
        return

    keyboard = {
        "inline_keyboard": [
            [{"text": "🇷🇺 Русский", "callback_data": "lang_ru"}],
            [{"text": "🇬🇧 English", "callback_data": "lang_en"}],
            [{"text": "🇺🇿 O'zbek", "callback_data": "lang_uz"}],
            [{"text": "🔙 Назад", "callback_data": "back_to_voice_settings"}]
        ]
    }

    send_telegram_message(
        chat_id,
        "🌐 <b>Выберите язык голосовых уведомлений</b>\n\n"
        "На каком языке озвучивать уведомления?",
        reply_markup=keyboard
    )


def set_voice_language(chat_id, lang):
    """Установить язык голосовых уведомлений"""
    user = get_user(chat_id)
    if not user:
        return

    from app.models.user_settings import UserSettings

    settings = UserSettings.query.filter_by(user_id=user.id).first()
    if not settings:
        settings = UserSettings(user_id=user.id)
        db.session.add(settings)

    settings.voice_language = lang
    db.session.commit()

    language_names = {
        'ru': 'Русский',
        'en': 'English',
        'uz': "O'zbek"
    }

    test_texts = {
        'ru': "Язык уведомлений изменен на русский",
        'en': "Notification language changed to English",
        'uz': "Xabarlar tili o'zbek tiliga o'zgartirildi"
    }

    VoiceNotificationService.send_voice_to_user(
        user_id=user.id,
        text=test_texts.get(lang, "Language changed"),
        title=f"🌐 {language_names.get(lang, lang)}",
        lang=lang
    )

    send_telegram_message(
        chat_id,
        f"🌐 Язык изменен на {language_names.get(lang, lang)}",
        reply_markup=back_button()
    )




@telegram_bp.route('/webhook', methods=['POST'])
def webhook():
    from flask import request
    data = request.get_json()

    print(f"📨 ВЕБХУК ВЫЗВАН: {data.get('message', {}).get('text', 'NO TEXT') if data else 'NO DATA'}")
    
    if not data:
        return jsonify({"ok": True}), 200

    if 'callback_query' in data:
        callback = data['callback_query']
        chat_id = str(callback['message']['chat']['id'])
        callback_data = callback['data']

        if callback_data.startswith('complaint_'):
            parts = callback_data.split('_')
            complaint_type = parts[1] if len(parts) > 1 else 'other'
            target_id = int(parts[2]) if len(parts) > 2 else None

            user_complaint_context[chat_id] = {
                'type': complaint_type,
                'target_id': target_id
            }

            send_telegram_message(
                chat_id,
                f"✅ Вы выбрали тип жалобы: {complaint_type}\n\n"
                f"Теперь отправьте текстовое или голосовое сообщение с описанием проблемы."
            )
            return jsonify({"ok": True}), 200

        elif callback_data.startswith('pay_now_'):
            parts = callback_data.split('_')
            if len(parts) >= 3:
                request_id = parts[2]
                amount_stars = int(parts[3]) if len(parts) > 3 else 10
                send_invoice(chat_id, request_id, amount_stars)
            return jsonify({"ok": True}), 200

        elif callback_data.startswith('cancel_pay_'):
            send_telegram_message(chat_id, "❌ Оплата отменена")
            return jsonify({"ok": True}), 200

        elif callback_data == "back_to_menu":
            send_telegram_message(chat_id, "🏠 <b>Главное меню</b>", reply_markup=main_keyboard())
            return jsonify({"ok": True}), 200

        elif callback_data.startswith('detail_'):
            request_id = callback_data.split('_')[1]
            send_telegram_message(chat_id, f"📋 Детали заявки #{request_id} смотрите на сайте")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith('chat_'):
            request_id = callback_data.split('_')[1]
            send_telegram_message(chat_id, f"💬 Чат по заявке #{request_id} доступен на сайте")
            return jsonify({"ok": True}), 200

        elif callback_data == "back_to_settings":
            from app.telegram.keyboards import settings_keyboard
            send_telegram_message(chat_id, "⚙️ <b>Настройки</b>", reply_markup=settings_keyboard())
            return jsonify({"ok": True}), 200

        elif callback_data == "test_voice":
            test_voice_notification(chat_id)
            return jsonify({"ok": True}), 200

        elif callback_data == "change_speed":
            from app.telegram.keyboards import speed_keyboard
            send_telegram_message(chat_id, "⚡ <b>Выберите скорость речи</b>", reply_markup=speed_keyboard())
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("speed_"):
            speed = callback_data.split("_")[1]
            from app.models.user_settings import UserSettings
            user = get_user(chat_id)
            if user:
                settings = UserSettings.query.filter_by(user_id=user.id).first()
                if settings:
                    settings.voice_speed = speed
                    db.session.commit()
                    speed_names = {'slow': '🐢 Медленно', 'normal': '🐇 Нормально', 'fast': '⚡ Быстро'}
                    send_telegram_message(chat_id, f"✅ Скорость изменена на: {speed_names.get(speed, speed)}")
                else:
                    send_telegram_message(chat_id, "❌ Настройки не найдены")
            return jsonify({"ok": True}), 200

        elif callback_data == "notification_types":
            from app.models.user_settings import UserSettings
            from app.telegram.keyboards import notification_types_keyboard
            user = get_user(chat_id)
            if user:
                settings = UserSettings.query.filter_by(user_id=user.id).first()
                if settings:
                    send_telegram_message(chat_id,
                                          "📋 <b>Типы уведомлений</b>\n\nНажмите на тип, чтобы включить/выключить:",
                                          reply_markup=notification_types_keyboard(settings))
                else:
                    send_telegram_message(chat_id, "❌ Настройки не найдены")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("toggle_notification_"):
            notif_type = callback_data.split("_")[2]
            from app.models.user_settings import UserSettings
            from app.telegram.keyboards import notification_types_keyboard
            user = get_user(chat_id)
            if user:
                settings = UserSettings.query.filter_by(user_id=user.id).first()
                if settings:
                    settings.notification_types[notif_type] = not settings.notification_types.get(notif_type, True)
                    db.session.commit()
                    send_telegram_message(chat_id, "✅ Обновлено",
                                          reply_markup=notification_types_keyboard(settings))
                else:
                    send_telegram_message(chat_id, "❌ Настройки не найдены")
            return jsonify({"ok": True}), 200

        elif callback_data == "back_to_requests":
            show_my_requests(chat_id)
            return jsonify({"ok": True}), 200

        elif callback_data == "refresh_requests":
            show_my_requests(chat_id)
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("request_detail_"):
            request_id = int(callback_data.split("_")[2])
            from app.telegram.keyboards import request_detail_keyboard
            request = Request.query.get(request_id)
            if request:
                text = f"""
        📋 <b>Заявка #{request.id}</b>

        📝 <b>Описание:</b> {request.description}
        📅 <b>Создана:</b> {request.created_at.strftime('%d.%m.%Y %H:%M')}
        📊 <b>Статус:</b> {request.status}
        💰 <b>Оплата:</b> {request.payment_status}
        """
                send_telegram_message(chat_id, text, reply_markup=request_detail_keyboard(
                    request_id, request.status, request.payment_status
                ))
            else:
                send_telegram_message(chat_id, "❌ Заявка не найдена")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("history_"):
            request_id = int(callback_data.split("_")[1])
            send_telegram_message(chat_id, f"📋 История по заявке #{request_id} доступна на сайте")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("status_"):
            request_id = int(callback_data.split("_")[1])
            send_telegram_message(chat_id, f"📊 Статус заявки #{request_id} доступен на сайте")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("confirm_diagnosis_"):
            request_id = int(callback_data.split("_")[2])
            send_telegram_message(chat_id, f"✅ Диагноз по заявке #{request_id} подтвержден!")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("add_photo_"):
            request_id = int(callback_data.split("_")[2])
            send_telegram_message(chat_id, f"📸 Отправьте фото для заявки #{request_id}")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("choose_expert_"):
            request_id = int(callback_data.split("_")[2])
            send_telegram_message(chat_id, f"👨‍🔬 Выбор эксперта для заявки #{request_id} доступен на сайте")
            return jsonify({"ok": True}), 200

        elif callback_data == "all_requests":
            show_my_requests(chat_id)
            return jsonify({"ok": True}), 200

        elif callback_data == "all_qr_codes":
            show_all_my_qr_codes(chat_id)
            return jsonify({"ok": True}), 200

        elif callback_data == "refresh_qr":
            show_my_qr_codes(chat_id)
            return jsonify({"ok": True}), 200

        elif callback_data == "admin_panel":
            from app.telegram.keyboards import admin_keyboard
            user = get_user(chat_id)
            if user and user.role == 'admin':
                send_telegram_message(chat_id, "🛠️ <b>Админ-панель</b>", reply_markup=admin_keyboard())
            else:
                send_telegram_message(chat_id, "❌ Доступ запрещен")
            return jsonify({"ok": True}), 200

        elif callback_data == "back_to_admin":
            from app.telegram.keyboards import admin_keyboard
            send_telegram_message(chat_id, "🛠️ <b>Админ-панель</b>", reply_markup=admin_keyboard())
            return jsonify({"ok": True}), 200

        elif callback_data == "refresh_pool":
            send_telegram_message(chat_id, "🔄 Пул групп обновлен")
            return jsonify({"ok": True}), 200

        elif callback_data == "create_group":
            send_telegram_message(chat_id, "📦 Создание новой группы... (функция в разработке)")
            return jsonify({"ok": True}), 200

        elif callback_data == "clear_groups":
            send_telegram_message(chat_id, "⚠️ Очистка групп... (функция в разработке)")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("get_invite_"):
            request_id = int(callback_data.split("_")[2])
            group = GroupService.get_group_by_request(request_id)
            if group and group.invite_link:
                send_telegram_message(chat_id, f"🔗 Ссылка на чат: {group.invite_link}")
            else:
                send_telegram_message(chat_id, f"❌ Чат по заявке #{request_id} не найден")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("members_"):
            request_id = int(callback_data.split("_")[1])
            send_telegram_message(chat_id, f"👥 Участники чата по заявке #{request_id} доступны на сайте")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("chat_stats_"):
            request_id = int(callback_data.split("_")[2])
            send_telegram_message(chat_id, f"📊 Статистика чата по заявке #{request_id} доступна на сайте")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("close_chat_"):
            request_id = int(callback_data.split("_")[2])
            close_group_chat(chat_id, request_id)
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("back_to_request_"):
            request_id = int(callback_data.split("_")[2])
            from app.telegram.keyboards import request_detail_keyboard
            request = Request.query.get(request_id)
            if request:
                text = f"""
        📋 <b>Заявка #{request.id}</b>

        📝 <b>Описание:</b> {request.description}
        📅 <b>Создана:</b> {request.created_at.strftime('%d.%m.%Y %H:%M')}
        📊 <b>Статус:</b> {request.status}
        💰 <b>Оплата:</b> {request.payment_status}
        """
                send_telegram_message(chat_id, text, reply_markup=request_detail_keyboard(
                    request_id, request.status, request.payment_status
                ))
            return jsonify({"ok": True}), 200

        elif callback_data == "cancel":
            send_telegram_message(chat_id, "❌ Операция отменена")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith('qr_select_'):
            request_id = int(callback_data.split('_')[2])
            process_request_selection(chat_id, request_id)
            return jsonify({"ok": True}), 200

        elif callback_data.startswith('view_qr_'):
            qr_id = int(callback_data.split('_')[2])
            handle_view_qr(chat_id, qr_id)
            return jsonify({"ok": True}), 200

        elif callback_data == 'cancel_qr':
            if chat_id in user_qr_context:
                del user_qr_context[chat_id]
            send_telegram_message(chat_id, "Создание QR-кода отменено")
            return jsonify({"ok": True}), 200

        elif callback_data == "voice_settings":
            show_voice_settings(chat_id)
            return jsonify({"ok": True}), 200

        elif callback_data == "toggle_voice":
            toggle_voice_notifications(chat_id)
            return jsonify({"ok": True}), 200

        elif callback_data == "toggle_quiet":
            toggle_quiet_hours(chat_id)
            return jsonify({"ok": True}), 200

        elif callback_data == "change_language":
            change_voice_language(chat_id)
            return jsonify({"ok": True}), 200

        elif callback_data.startswith("lang_"):
            lang = callback_data.split("_")[1]
            set_voice_language(chat_id, lang)
            return jsonify({"ok": True}), 200

        elif callback_data == "back_to_voice_settings":
            show_voice_settings(chat_id)
            return jsonify({"ok": True}), 200

        elif callback_data.startswith('confirm_close_'):
            request_id = int(callback_data.split('_')[2])
            confirm_close_group(chat_id, request_id)
            return jsonify({"ok": True}), 200

        elif callback_data.startswith('cancel_close_'):
            request_id = int(callback_data.split('_')[2])
            send_telegram_message(chat_id, f"❌ Закрытие чата #{request_id} отменено")
            return jsonify({"ok": True}), 200

        elif callback_data.startswith('create_chat_'):
            request_id = int(callback_data.split('_')[2])
            start_group_chat(chat_id, request_id)
            return jsonify({"ok": True}), 200

        return jsonify({"ok": True}), 200

    if 'pre_checkout_query' in data:
        query = data['pre_checkout_query']
        token = current_app.config.get('TELEGRAM_BOT_TOKEN')
        url = f"https://api.telegram.org/bot{token}/answerPreCheckoutQuery"

        requests.post(url, json={
            "pre_checkout_query_id": query['id'],
            "ok": True
        })

        return jsonify({"ok": True}), 200

    if 'message' in data and 'successful_payment' in data['message']:
        message = data['message']
        chat_id = str(message['chat']['id'])
        payment = message['successful_payment']

        payload = payment['invoice_payload']
        amount_stars = payment['total_amount']
        charge_id = payment.get('telegram_payment_charge_id', '')

        handle_successful_payment(chat_id, payload, charge_id, amount_stars)
        return jsonify({"ok": True}), 200

    if 'message' in data:
        message = data['message']
        chat_id = str(message['chat']['id'])
        message_id = message.get('message_id')

        if 'voice' in message:
            user = get_user(chat_id)
            if user:
                if hasattr(user, 'is_blocked') and user.is_blocked:
                    send_telegram_message(
                        chat_id,
                        f"🚫 <b>Вы заблокированы</b>\n\n"
                        f"Причина: {user.block_reason or 'Нарушение правил'}\n"
                        f"Для разблокировки обратитесь в поддержку."
                    )
                    return jsonify({"ok": True}), 200
                handle_voice_message(chat_id, message['voice'], user.id)
            else:
                send_telegram_message(chat_id, "❌ Сначала подключите аккаунт через /start")
            return jsonify({"ok": True}), 200

        text = message.get('text', '').strip()
        if text:
            user = get_user(chat_id)

            if user:
                if hasattr(user, 'is_blocked') and user.is_blocked:
                    send_telegram_message(
                        chat_id,
                        f"🚫 <b>Вы заблокированы</b>\n\n"
                        f"Причина: {user.block_reason or 'Нарушение правил'}\n"
                        f"Для разблокировки обратитесь в поддержку."
                    )
                    if message_id:
                        delete_telegram_message(chat_id, message_id)

                    return jsonify({"ok": True}), 200

                if hasattr(user, 'is_muted') and user.is_muted:
                    if user.muted_until and datetime.utcnow() < user.muted_until:
                        send_telegram_message(
                            chat_id,
                            f"🔇 <b>Вы временно ограничены</b>\n\n"
                            f"Вы не можете отправлять сообщения до {user.muted_until.strftime('%H:%M')}.\n"
                            f"Причина: множественные нарушения правил."
                        )
                        if message_id:
                            delete_telegram_message(chat_id, message_id)
                        return jsonify({"ok": True}), 200
                    else:
                        user.is_muted = False
                        user.muted_until = None
                        db.session.commit()

                result = ModerationService.check_message(text, user.id, chat_id)
                print(f"Moderation result: {result}")

                if not result['is_allowed']:
                    send_telegram_message(chat_id, result['message'])
                    return jsonify({"ok": True}), 200

                if result['action'] == 'warn' and result['message']:
                    send_telegram_message(chat_id, result['message'])

            else:
                profanity_patterns = [
                    r'ху[йеюяи]', r'пизд[аеиюя]', r'бля[дт]', r'еба[тть]',
                    r'хуйн[яю]', r'пизд[ец]'
                ]
                for pattern in profanity_patterns:
                    if re.search(pattern, text, re.IGNORECASE):
                        send_telegram_message(
                            chat_id,
                            "⚠️ <b>Сообщение заблокировано</b>\n\n"
                            "Обнаружена нецензурная лексика.\n"
                            "Пожалуйста, выражайтесь культурно."
                        )
                        return jsonify({"ok": True}), 200

            process_message(chat_id, text)

        return jsonify({"ok": True}), 200

    return jsonify({"ok": True}), 200