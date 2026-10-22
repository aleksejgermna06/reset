import requests
from flask import current_app

def send_telegram_message(chat_id, text, reply_markup=None):
    """Отправить сообщение в Telegram"""
    token = current_app.config.get('TELEGRAM_BOT_TOKEN')
    if not token:
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if reply_markup:
        payload["reply_markup"] = reply_markup

    try:
        response = requests.post(url, json=payload, timeout=10)
        return True
    except Exception as e:
        return False