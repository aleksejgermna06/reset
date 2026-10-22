from flask import request, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_restx import Resource, Namespace, fields
from injector import inject
from app.telegram.service import TelegramService
from app.models.telegram_integrations import TelegramIntegration
from app import db
from flask import request
from app.telegram.service_complaints import ComplaintService
from app.core.role_check import admin_required

telegram_ns = Namespace('telegram', description='Telegram интеграция')
complaints_ns = Namespace('complaints', description='Жалобы')

def get_current_user_id():
    from flask_jwt_extended import get_jwt_identity
    return int(get_jwt_identity())


@telegram_ns.route('/generate-code')
class GenerateCode(Resource):
    @jwt_required()
    def post(self):
        user_id = get_current_user_id()

        integration = TelegramIntegration.query.filter_by(user_id=user_id).first()
        if not integration:
            integration = TelegramIntegration(user_id=user_id)
            db.session.add(integration)
            db.session.commit()

        code = integration.generate_verification_code()

        db.session.refresh(integration)

        return {
            'code': code,
            'expires_in': 600,
            'bot_username': current_app.config.get('TELEGRAM_BOT_NAME', 'DetectiveForPlantsBot')
        }, 200

@telegram_ns.route('/status')
class TelegramStatus(Resource):
    @jwt_required()
    def get(self):
        user_id = get_current_user_id()

        integration = TelegramIntegration.query.filter_by(user_id=user_id).first()

        if integration and integration.is_active:
            return {
                'is_active': True,
                'chat_id': integration.chat_id,
                'verified_at': integration.verified_at.isoformat() if integration.verified_at else None,
                'notifications_sent': integration.notifications_sent,
                'notifications_failed': integration.notifications_failed
            }, 200
        else:
            return {'is_active': False}, 200


@telegram_ns.route('/disconnect')
class TelegramDisconnect(Resource):
    @jwt_required()
    def post(self):
        user_id = get_current_user_id()

        integration = TelegramIntegration.query.filter_by(user_id=user_id).first()
        if integration:
            integration.is_active = False
            integration.chat_id = None
            integration.verification_code = None
            integration.verification_expires_at = None
            db.session.commit()

        return {'message': 'Telegram disconnected'}, 200


@telegram_ns.route('/test')
class TelegramTest(Resource):
    @jwt_required()
    def post(self):
        user_id = get_current_user_id()
        from datetime import datetime

        test_message = f"""🔔 <b>Тестовое уведомление</b>
Привет! Это тестовое сообщение от Detective for Plants.
Если вы его видите — значит, всё настроено правильно! 🌿
Время отправки: {datetime.now().strftime("%H:%M:%S")}"""

        success = TelegramService.send_to_user(
            user_id=user_id,
            title="Тест",
            message=test_message
        )

        if success:
            return {'message': 'Test message sent'}, 200
        else:
            return {'error': 'Failed to send test message. Check your connection.'}, 500


@complaints_ns.route('')
class ComplaintsList(Resource):
    @jwt_required()
    @admin_required
    def get(self):
        """Получить список жалоб (админка)"""
        status = request.args.get('status')
        limit = request.args.get('limit', 50, type=int)
        offset = request.args.get('offset', 0, type=int)

        return ComplaintService.get_all_complaints(status, limit, offset), 200


@complaints_ns.route('/<int:complaint_id>')
class ComplaintDetail(Resource):
    @jwt_required()
    @admin_required
    def put(self, complaint_id):
        """Обновить статус жалобы"""
        data = request.get_json()
        admin_id = get_jwt_identity()

        return ComplaintService.update_status(
            complaint_id=complaint_id,
            status=data.get('status'),
            admin_id=admin_id,
            admin_response=data.get('response')
        ), 200
