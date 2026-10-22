from flask_restx import Namespace, Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.sockets.service import NotificationService
from flask import request

notifications_ns = Namespace('notifications', description='Уведомления')


@notifications_ns.route('')
class UserNotifications(Resource):
    @jwt_required()
    def get(self):
        """Получить уведомления пользователя"""
        user_id = get_jwt_identity()
        unread_only = request.args.get('unread_only', 'false').lower() == 'true'

        notifications = NotificationService.get_user_notifications(user_id, unread_only=unread_only)
        unread_count = len([n for n in notifications if not n['is_read']])

        return {
            'notifications': notifications,
            'unread_count': unread_count
        }, 200


@notifications_ns.route('/<int:notification_id>/read')
class MarkNotificationRead(Resource):
    @jwt_required()
    def post(self, notification_id):
        """Отметить уведомление как прочитанное"""
        user_id = get_jwt_identity()
        result = NotificationService.mark_as_read(notification_id, user_id)

        if result:
            return {'message': 'Notification marked as read'}, 200
        return {'error': 'Notification not found'}, 404


@notifications_ns.route('/read-all')
class MarkAllNotificationsRead(Resource):
    @jwt_required()
    def post(self):
        """Отметить все уведомления как прочитанные"""
        user_id = get_jwt_identity()
        NotificationService.mark_all_as_read(user_id)
        return {'message': 'All notifications marked as read'}, 200


@notifications_ns.route('/unread-count')
class UnreadNotificationsCount(Resource):
    @jwt_required()
    def get(self):
        """Получить количество непрочитанных уведомлений"""
        user_id = get_jwt_identity()
        notifications = NotificationService.get_user_notifications(user_id, unread_only=True)
        return {'unread_count': len(notifications)}, 200