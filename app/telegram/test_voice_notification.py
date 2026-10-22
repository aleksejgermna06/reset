from app import create_app, db
from app.telegram.voice_notifications import VoiceNotificationService
from app.telegram.notifications import send_telegram_notification


def test_voice_notification():
    app = create_app()
    with app.app_context():
        print("Тест 1: Отправка голосового сообщения...")
        success = VoiceNotificationService.send_voice_to_user(
            user_id=1,
            text="Это тестовое голосовое уведомление. Если вы это слышите, значит все работает!",
            title="🧪 Тестовое уведомление",
            lang='ru'
        )
        print(f"Результат: {'✅ Успешно' if success else '❌ Ошибка'}")

        print("\nТест 2: Отправка через универсальную функцию...")
        success = send_telegram_notification(
            user_id=1,
            title="Новый статус заявки",
            message="Ваша заявка #123 изменила статус на 'В работе'",
            use_voice=True
        )
        print(f"Результат: {'✅ Успешно' if success else '❌ Ошибка'}")


if __name__ == "__main__":
    test_voice_notification()