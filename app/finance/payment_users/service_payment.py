from decimal import Decimal
from datetime import datetime
import uuid
from typing import Dict

from app.models.expert_response import ExpertResponse as Response

from app import db
from app.finance.payment_users.transaction_enums import PaymentMethod
from app.finance.withdrawal_experts.withdrawal_enums import FinanceConstants
from app.finance.balance_admins.repository_balance import BalanceRepository
from app.finance.payment_users.repository_transaction import TransactionRepository
from app.finance.withdrawal_experts.service_expert_finance import ExpertFinanceService
from app.finance.webhook_dispatcher.service_idempotency import IdempotencyService
from app.finance.webhook_dispatcher.service_rate_limit import RateLimitService
from app.finance.webhook_dispatcher.service_webhook import WebhookService
from app.models.financial_transactions import FinancialTransaction

from app.finance.payment_users.transaction_enums import TransactionStatus, TransactionType
from app.core.error_handlers.service_error import ServiceError
from app.core.error_handlers.error_code import ErrorCode
from app.finance.payment_validation import PaymentValidator
import logging

from app.telegram.service import TelegramService

logger = logging.getLogger(__name__)


class PaymentService:

    def __init__(self):
        self.transaction_repo = TransactionRepository()
        self.balance_repo = BalanceRepository()
        self.expert_service = ExpertFinanceService()
        self.rate_limiter = RateLimitService()

    @RateLimitService().limit({
        'minute': 5,
        'hour': 20,
        'day': 50
    }, key_prefix='payment')
    @IdempotencyService.idempotent(ttl_hours=24)
    def create_payment(
            self,
            request_id: int,
            user_id: int,
            payment_method: str = PaymentMethod.CARD
    ) -> Dict:

        existing_payment = self.transaction_repo.get_payment_by_request(request_id)
        if existing_payment and existing_payment.status == TransactionStatus.COMPLETED:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="Заявка уже оплачена"
            )

        selected_response = Response.query.filter_by(
            request_id=request_id,
            status='accepted'
        ).first()

        if not selected_response:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="Эксперт еще не выбран"
            )

        amount = Decimal(str(selected_response.price))
        expert_amount = amount * Decimal(str(FinanceConstants.EXPERT_PERCENT)) / Decimal('100')
        admin_fee = amount * Decimal(str(FinanceConstants.ADMIN_PERCENT)) / Decimal('100')

        transaction = FinancialTransaction(
            request_id=request_id,
            user_id=user_id,
            expert_id=selected_response.expert_id,
            amount=amount,
            expert_amount=expert_amount,
            admin_fee=admin_fee,
            transaction_type=TransactionType.PAYMENT,
            status=TransactionStatus.PENDING,
            payment_method=payment_method,
            payment_id=f"PAY_{uuid.uuid4().hex[:12]}",
            transaction_metadata={
                "response_id": selected_response.id,
                "expert_name": selected_response.expert.username if selected_response.expert else None
            }
        )

        saved_transaction = self.transaction_repo.create(transaction)

        if saved_transaction.id is None:
            raise ValueError("Transaction ID not generated")

        payment_url = self._generate_payment_url(saved_transaction.id, amount)
        saved_transaction.payment_url = payment_url
        db.session.commit()

        result = {
            "transaction_id": saved_transaction.id,
            "amount": float(amount),
            "payment_url": payment_url,
            "expires_in": 3600,
            "message": "Платеж создан. После оплаты эксперт получит свои средства."
        }

        expert_id = selected_response.expert_id
        expert = selected_response.expert
        try:
            from app.run import socketio
            from app.models.notification import Notification
            from app.profiles.enums.notification_type_enum import NotificationType

            notification = Notification(
                to_user_id=expert_id,
                from_user_id=user_id,
                message=f"Создан платеж на заявку #{request_id} на сумму {float(amount)} Br. Ожидайте подтверждения оплаты.",
                notification_type=NotificationType.IN_APP,
                is_read=False
            )
            db.session.add(notification)
            db.session.flush()

            socketio.emit('new_notification', {
                'id': notification.id,
                'message': notification.message,
                'type': 'payment_created',
                'request_id': request_id,
                'amount': float(amount),
                'created_at': notification.created_at.isoformat() if notification.created_at else None
            }, room=f'user_{expert_id}')

            logger.info(f"WebSocket notification sent to expert {expert_id} for payment creation")

        except Exception as e:
            logger.error(f"Failed to send WebSocket notification: {e}")

        if expert and expert.webhook_url:
            WebhookService.create_webhook(
                event_type="payment.created",
                payload={
                    "transaction_id": saved_transaction.id,
                    "request_id": request_id,
                    "amount": float(amount),
                    "user_id": user_id,
                    "expert_id": expert_id
                },
                url=expert.webhook_url
            )

        return result

    def _generate_payment_url(self, transaction_id: int, amount: Decimal) -> str:
        if transaction_id is None:
            raise ValueError("transaction_id cannot be None")

        return f"/api/v1/finance/payments/mock-pay/{transaction_id}?amount={float(amount)}"

    def process_payment_callback(self, transaction_id: int, callback_data: Dict) -> Dict:
        """Обработка callback от платежной системы"""
        from app.run import socketio
        from app.models.notification import Notification
        from app.profiles.enums.notification_type_enum import NotificationType

        transaction = self.transaction_repo.get_by_id(transaction_id)

        if not transaction:
            raise ServiceError(code=ErrorCode.NOT_FOUND)

        if transaction.status == TransactionStatus.COMPLETED:
            return {"message": "Payment already processed"}

        transaction = self.transaction_repo.update_status(
            transaction_id,
            TransactionStatus.COMPLETED,
            datetime.utcnow()
        )

        from app.models.request import Request
        request = Request.query.get(transaction.request_id)
        if request:
            request.status = "in_progress"
            request.selected_expert_id = transaction.expert_id
            request.payment_status = 'paid'
            request.paid_at = datetime.utcnow()
            db.session.commit()

        self.expert_service.credit_expert(
            expert_id=transaction.expert_id,
            amount=transaction.expert_amount,
            request_id=transaction.request_id
        )

        try:
            notification_expert = Notification(
                to_user_id=transaction.expert_id,
                from_user_id=transaction.user_id,
                message=f"✅ Оплата заявки #{transaction.request_id} прошла успешно! Сумма: {float(transaction.amount)} Br. Вы получите {float(transaction.expert_amount)} Br",
                notification_type=NotificationType.IN_APP,
                is_read=False
            )
            db.session.add(notification_expert)

            socketio.emit('new_notification', {
                'id': notification_expert.id,
                'message': notification_expert.message,
                'type': 'payment_completed',
                'request_id': transaction.request_id,
                'amount': float(transaction.amount)
            }, room=f'user_{transaction.expert_id}')

        except Exception as e:
            logger.error(f"Failed to send expert payment notification: {e}")

        try:
            telegram_title = "💰 Получена оплата"
            telegram_message = f"Заявка #{transaction.request_id} оплачена\n\n💸 Сумма: {float(transaction.amount)} Br\n💰 Ваша сумма: {float(transaction.expert_amount)} Br"

            telegram_success = TelegramService.send_to_user(
                user_id=transaction.expert_id,
                title=telegram_title,
                message=telegram_message
            )

            if telegram_success:
                logger.info(f"✅ Telegram payment notification sent to expert {transaction.expert_id}")
            else:
                logger.info(f"⚠️ Telegram not connected for expert {transaction.expert_id}")

        except Exception as e:
            logger.error(f"Failed to send Telegram notification to expert: {e}")

        try:
            notification_client = Notification(
                to_user_id=transaction.user_id,
                from_user_id=transaction.expert_id,
                message=f"✅ Оплата заявки #{transaction.request_id} прошла успешно! Эксперт приступит к работе.",
                notification_type=NotificationType.IN_APP,
                is_read=False
            )
            db.session.add(notification_client)

            socketio.emit('new_notification', {
                'id': notification_client.id,
                'message': notification_client.message,
                'type': 'payment_success',
                'request_id': transaction.request_id
            }, room=f'user_{transaction.user_id}')

        except Exception as e:
            logger.error(f"Failed to send client payment notification: {e}")

        try:
            telegram_title = "💰 Оплата прошла успешно"
            telegram_message = f"Заявка #{transaction.request_id} оплачена\n\n💸 Сумма: {float(transaction.amount)} Br\n\nЭксперт приступит к работе"

            telegram_success = TelegramService.send_to_user(
                user_id=transaction.user_id,
                title=telegram_title,
                message=telegram_message
            )

            if telegram_success:
                logger.info(f"Telegram payment notification sent to client {transaction.user_id}")
            else:
                logger.info(f"Telegram not connected for client {transaction.user_id}")

        except Exception as e:
            logger.error(f"Failed to send Telegram notification to client: {e}")

        db.session.commit()

        return {
            "message": "Payment processed successfully",
            "transaction_id": transaction.id,
            "expert_credited": float(transaction.expert_amount) if transaction.expert_amount else 0
        }

    @IdempotencyService.idempotent(ttl_hours=24)
    def mock_pay(self, transaction_id: int, user_id: int) -> Dict:
        """Тестовая оплата"""
        from app.run import socketio
        from app.models.notification import Notification
        from app.profiles.enums.notification_type_enum import NotificationType

        transaction = self.transaction_repo.get_by_id(transaction_id)

        if not transaction:
            raise ServiceError(
                code=ErrorCode.NOT_FOUND,
                message="Transaction not found"
            )

        if transaction.status == TransactionStatus.COMPLETED:
            return {"message": "Already paid"}

        result = self.process_payment_callback(transaction_id, {})

        try:
            notification = Notification(
                to_user_id=user_id,
                from_user_id=transaction.expert_id,
                message=f"Оплата заявки #{transaction.request_id} выполнена! В реальном проекте средства будут зачислены после реальной оплаты.",
                notification_type=NotificationType.IN_APP,
                is_read=False
            )
            db.session.add(notification)

            socketio.emit('new_notification', {
                'id': notification.id,
                'message': notification.message,
                'type': 'test_payment',
                'request_id': transaction.request_id
            }, room=f'user_{user_id}')

            db.session.commit()

        except Exception as e:
            logger.error(f"Failed to send test payment notification: {e}")

        return result


    def process_mock_payment(self, transaction_id: int, user_id: int, payment_data: dict) -> dict:

        transaction = self._get_transaction(transaction_id, user_id)

        payment_method = payment_data.get('method', 'card')
        self._validate_payment_data(payment_method, payment_data)

        transaction.payment_method = payment_method
        db.session.commit()

        self.mock_pay(transaction_id, user_id)

        return {
            "success": True,
            "message": "Платеж успешно обработан",
            "transaction_id": transaction_id
        }

    def _get_transaction(self, transaction_id: int, user_id: int) -> FinancialTransaction:
        transaction = FinancialTransaction.query.get(transaction_id)

        if not transaction:
            raise ServiceError(code=ErrorCode.NOT_FOUND, message="Transaction not found")

        return transaction

    def _validate_payment_data(self, method: str, data: dict):
        validators = {
            'card': self._validate_card,
            'sbol': self._validate_sbol,
            'yoomoney': self._validate_yoomoney
        }

        validator = validators.get(method)
        if not validator:
            raise ServiceError(code=ErrorCode.NOT_FOUND, message="Неизвестный способ оплаты")


    def _validate_card(self, data: dict) -> tuple:
        return PaymentValidator.validate_card({
            'card_number': data.get('card_number'),
            'expiry': data.get('expiry'),
            'cvv': data.get('cvv'),
            'cardholder': data.get('cardholder')
        })

    def _validate_sbol(self, data: dict) -> tuple:
        return PaymentValidator.validate_sbol({
            'phone': data.get('phone'),
            'account': data.get('account')
        })

    def _validate_yoomoney(self, data: dict) -> tuple:
        return PaymentValidator.validate_yoomoney({
            'email': data.get('email'),
            'password': data.get('password')
        })

    def get_request_transactions(self, request_id: int, user_id: int) -> dict:
        """Получить транзакции по заявке (только успешные платежи)"""
        from app.models.request import Request
        from app.models.expert_response import ExpertResponse
        from app.models.financial_transactions import FinancialTransaction
        from app.core.error_handlers.service_error import ServiceError
        from app.core.error_handlers.error_code import ErrorCode

        request_obj = Request.query.get(request_id)
        if not request_obj:
            raise ServiceError(
                code=ErrorCode.NOT_FOUND,
                message=f"Request {request_id} not found"
            )

        is_client = request_obj.client_id == user_id
        is_accepted_expert = ExpertResponse.query.filter_by(
            request_id=request_id,
            expert_id=user_id,
            status="accepted"
        ).first() is not None

        if not is_client and not is_accepted_expert:
            raise ServiceError(
                code=ErrorCode.FORBIDDEN,
                message="Access denied"
            )

        result = []

        if is_client:
            transactions = FinancialTransaction.query.filter(
                FinancialTransaction.request_id == request_id,
                FinancialTransaction.transaction_type == 'payment',
                FinancialTransaction.status == 'completed'
            ).order_by(FinancialTransaction.created_at.desc()).all()

            for t in transactions:
                result.append({
                    "id": t.id,
                    "request_id": t.request_id,
                    "amount": float(t.amount) if t.amount else 0,
                    "admin_fee": float(t.admin_fee) if t.admin_fee else 0,
                    "expert_amount": float(t.expert_amount) if t.expert_amount else 0,
                    "status": t.status,
                    "transaction_type": t.transaction_type,
                    "payment_method": t.payment_method,
                    "payment_id": t.payment_id,
                    "payment_url": t.payment_url,
                    "created_at": t.created_at.isoformat() if t.created_at else None,
                    "paid_at": t.paid_at.isoformat() if t.paid_at else None,
                    "completed_at": t.completed_at.isoformat() if t.completed_at else None
                })
        else:
            transactions = FinancialTransaction.query.filter(
                FinancialTransaction.request_id == request_id,
                FinancialTransaction.transaction_type == 'expert_earning',
                FinancialTransaction.status == 'completed'
            ).order_by(FinancialTransaction.created_at.desc()).all()

            for t in transactions:
                result.append({
                    "id": t.id,
                    "request_id": t.request_id,
                    "amount": float(t.amount) if t.amount else 0,
                    "expert_amount": float(t.expert_amount) if t.expert_amount else 0,
                    "status": t.status,
                    "transaction_type": t.transaction_type,
                    "created_at": t.created_at.isoformat() if t.created_at else None,
                    "completed_at": t.completed_at.isoformat() if t.completed_at else None
                })

        return {
            "transactions": result,
            "role": "client" if is_client else "expert",
            "has_paid": len(result) > 0
        }