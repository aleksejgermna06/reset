import logging
from app.celery_app import celery
from app.telegram.service import TelegramService

logger = logging.getLogger(__name__)


@celery.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def send_response_notification(self, request_id: int, expert_id: int, price: float, expert_username: str,
                               client_id: int):
    from app import create_app
    app = create_app()

    with app.app_context():
        from app import db
        from app.models.notification import Notification
        from app.profiles.enums.notification_type_enum import NotificationType
        from app.run import socketio

        try:
            logger.info(f"Starting notification task for request {request_id}, client {client_id}")

            notification = Notification(
                to_user_id=client_id,
                from_user_id=expert_id,
                message=f"Эксперт {expert_username} откликнулся на вашу заявку #{request_id}! Стоимость: {price} Br",
                notification_type=NotificationType.IN_APP,
                is_read=False
            )

            db.session.add(notification)
            db.session.commit()

            socketio.emit('new_notification', {
                'id': notification.id,
                'message': notification.message,
                'type': 'new_response',
                'request_id': request_id,
                'expert_id': expert_id,
                'expert_name': expert_username,
                'price': float(price),
                'created_at': notification.created_at.isoformat() if notification.created_at else None
            }, room=f'user_{client_id}')

            logger.info(f"In-app notification sent to user {client_id} for request {request_id}")

            logger.info(f"Attempting to send Telegram to user {client_id}")

            telegram_title = "📝 Новый отклик на заявку"
            telegram_message = f"Эксперт {expert_username} оставил отклик\n\n💰 Цена: {price} Br\n📋 Заявка #{request_id}"

            try:
                telegram_success = TelegramService.send_to_user(
                    user_id=client_id,
                    title=telegram_title,
                    message=telegram_message
                )

                if telegram_success:
                    logger.info(f"Telegram notification sent to user {client_id}")
                else:
                    logger.info(f"Telegram not connected for user {client_id}")
            except Exception as e:
                logger.error(f"Telegram error: {e}", exc_info=True)

            return {
                'status': 'success',
                'notification_id': notification.id,
                'photo_id': None
            }

        except Exception as e:
            logger.error(f"Failed to send notification: {e}", exc_info=True)
            db.session.rollback()
            raise