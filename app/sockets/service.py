from app import db
from app.models.notification import Notification
from app.run import socketio
from app.profiles.enums.notification_type_enum import NotificationType
import logging

logger = logging.getLogger(__name__)


class NotificationService:

    @staticmethod
    def create_notification(to_user_id: int, message: str, notification_type: NotificationType,
                            from_user_id: int = None):
        try:
            notification = Notification(
                to_user_id=to_user_id,
                from_user_id=from_user_id,
                message=message,
                notification_type=notification_type,
                is_read=False
            )
            db.session.add(notification)
            db.session.commit()
            return notification
        except Exception as e:
            logger.error(f"Error creating notification: {e}")
            db.session.rollback()
            return None

    @staticmethod
    def notify_new_request(request_id: int, client_id: int):
        try:
            from app.models.user import User
            experts = User.query.filter_by(role='expert').all()

            for expert in experts:
                notification = NotificationService.create_notification(
                    to_user_id=expert.id,
                    message=f'Новая заявка #{request_id}! Требует внимания экспертов',
                    notification_type=NotificationType.IN_APP,
                    from_user_id=client_id
                )

                if notification:
                    socketio.emit('new_request', {
                        'id': notification.id,
                        'request_id': request_id,
                        'message': f'Новая заявка #{request_id}!',
                        'timestamp': notification.created_at.isoformat()
                    }, room=f'user_{expert.id}')

            logger.info(f"New request notifications sent to {len(experts)} experts")
        except Exception as e:
            logger.error(f"Error in notify_new_request: {e}")

    @staticmethod
    def notify_diagnosis_ready(request_id: int, client_id: int, expert_id: int):
        try:
            notification = NotificationService.create_notification(
                to_user_id=client_id,
                message=f'Диагноз для заявки #{request_id} готов!',
                notification_type=NotificationType.IN_APP,
                from_user_id=expert_id
            )

            if notification:
                socketio.emit('diagnosis_ready', {
                    'id': notification.id,
                    'request_id': request_id,
                    'message': f'Диагноз для заявки #{request_id} готов к просмотру'
                }, room=f'user_{client_id}')

            logger.info(f"Diagnosis ready notification sent to client {client_id}")
        except Exception as e:
            logger.error(f"Error in notify_diagnosis_ready: {e}")

    @staticmethod
    def notify_payment_completed(request_id: int, client_id: int, expert_id: int):
        try:
            notification = NotificationService.create_notification(
                to_user_id=expert_id,
                message=f'Заявка #{request_id} оплачена! Можете приступать к работе.',
                notification_type=NotificationType.IN_APP,
                from_user_id=client_id
            )

            if notification:
                socketio.emit('payment_completed', {
                    'id': notification.id,
                    'request_id': request_id,
                    'message': f'Заявка #{request_id} оплачена'
                }, room=f'user_{expert_id}')

            logger.info(f"Payment completed notification sent to expert {expert_id}")
        except Exception as e:
            logger.error(f"Error in notify_payment_completed: {e}")

    @staticmethod
    def notify_expert_selected(request_id: int, expert_id: int, client_id: int):
        try:
            notification = NotificationService.create_notification(
                to_user_id=expert_id,
                message=f'Вас выбрали экспертом для заявки #{request_id}! Ожидайте оплаты.',
                notification_type=NotificationType.IN_APP,
                from_user_id=client_id
            )

            if notification:
                socketio.emit('expert_selected', {
                    'id': notification.id,
                    'request_id': request_id,
                    'message': f'Вас выбрали экспертом для заявки #{request_id}'
                }, room=f'user_{expert_id}')

            logger.info(f"Expert selected notification sent to expert {expert_id}")
        except Exception as e:
            logger.error(f"Error in notify_expert_selected: {e}")

    @staticmethod
    def get_user_notifications(user_id: int, limit: int = 20, unread_only: bool = False):
        query = Notification.query.filter_by(to_user_id=user_id)

        if unread_only:
            query = query.filter_by(is_read=False)

        notifications = query.order_by(Notification.created_at.desc()).limit(limit).all()
        return [n.to_dict() for n in notifications]

    @staticmethod
    def mark_as_read(notification_id: int, user_id: int):
        notification = Notification.query.filter_by(id=notification_id, to_user_id=user_id).first()
        if notification:
            notification.is_read = True
            db.session.commit()
            return True
        return False

    @staticmethod
    def mark_all_as_read(user_id: int):
        Notification.query.filter_by(to_user_id=user_id, is_read=False).update({'is_read': True})
        db.session.commit()

