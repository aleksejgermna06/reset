from flask_restx import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask import request

from app.finance.payment_users.service_payment import PaymentService
from app.finance.payment_users.models_payment import (payment_ns, payment_request_model, payment_callback_model,
                                                      transaction_response_model, payment_response_model,
                                                      telegram_payment_request_model)


@payment_ns.route("/requests/<int:request_id>")
class CreatePayment(Resource):
    @payment_ns.expect(payment_request_model)
    @payment_ns.response(200, "Платеж создан", payment_response_model)
    @jwt_required()
    def post(self, request_id):
        """Создать платеж для заявки"""
        user_id = get_jwt_identity()
        data = request.get_json() or {}

        service = PaymentService()
        result = service.create_payment(
            request_id=request_id,
            user_id=user_id,
            payment_method=data.get("payment_method", "card")
        )

        return {
            "transaction_id": result["transaction_id"],
            "amount": result["amount"],
            "payment_url": result["payment_url"],
            "expires_in": result["expires_in"],
            "message": result["message"]
        }, 200


@payment_ns.route("/callback/<int:transaction_id>")
class PaymentCallback(Resource):
    @payment_ns.expect(payment_callback_model)
    @payment_ns.response(200, "Callback обработан")
    def post(self, transaction_id):
        """Callback от платежной системы"""
        data = request.get_json() or {}

        service = PaymentService()
        result = service.process_payment_callback(transaction_id, data)

        return result, 200


@payment_ns.route("/mock-pay/<int:transaction_id>")
class MockPayment(Resource):

    @jwt_required()
    def post(self, transaction_id):
        """Обработка тестового платежа"""
        user_id = get_jwt_identity()
        data = request.get_json() or {}

        return PaymentService().process_mock_payment(
            transaction_id=transaction_id,
            user_id=user_id,
            payment_data=data
        )

    @staticmethod
    def get(transaction_id):
        """GET: Перенаправление на страницу оплаты"""
        from app.models.financial_transactions import FinancialTransaction
        from flask import redirect

        transaction = FinancialTransaction.query.get(transaction_id)
        if not transaction:
            return {"error": "Transaction not found"}, 404

        return redirect(
            f'/mock-payment?transaction_id={transaction_id}&amount={float(transaction.amount)}&request_id={transaction.request_id}'
        )

@payment_ns.route("/requests/<int:request_id>/transactions")
class RequestTransactions(Resource):

    @payment_ns.response(200, "Транзакции заявки", [transaction_response_model])
    @jwt_required()
    def get(self, request_id):
        current_user_id = int(get_jwt_identity())

        return PaymentService().get_request_transactions(
            request_id=request_id,
            user_id=current_user_id
        )



@payment_ns.route("/telegram-stars")
class TelegramStarsPayment(Resource):
    @payment_ns.expect(telegram_payment_request_model)
    @payment_ns.response(200, "Платеж через Telegram Stars создан")
    @jwt_required()
    def post(self):

        user_id = get_jwt_identity()
        data = request.get_json()
        request_id = data.get('request_id')
        amount_stars = data.get('amount_stars', 10)

        from app.models.financial_transactions import FinancialTransaction
        from app.finance.payment_users.transaction_enums import TransactionStatus, TransactionType
        from app.finance.payment_users.repository_transaction import TransactionRepository
        from app.models.request import Request

        request_obj = Request.query.get(request_id)
        if not request_obj or request_obj.client_id != user_id:
            return {'error': 'Request not found'}, 404

        from app.models.expert_response import ExpertResponse
        accepted_response = ExpertResponse.query.filter_by(
            request_id=request_id,
            status='accepted'
        ).first()

        if not accepted_response:
            return {'error': 'No expert selected'}, 400

        amount_rub = amount_stars * 7

        transaction = FinancialTransaction(
            request_id=request_id,
            user_id=user_id,
            expert_id=accepted_response.expert_id,
            amount=amount_rub,
            expert_amount=amount_rub * 0.7,
            admin_fee=amount_rub * 0.3,
            transaction_type=TransactionType.PAYMENT,
            status=TransactionStatus.PENDING,
            payment_method='telegram_stars'
        )

        repo = TransactionRepository()
        saved_transaction = repo.create(transaction)

        import time
        payload = f"stars_{saved_transaction.id}_{request_id}_{int(time.time())}"

        return {
            'transaction_id': saved_transaction.id,
            'request_id': request_id,
            'amount_rub': float(amount_rub),
            'amount_stars': amount_stars,
            'payload': payload,
            'status': 'pending'
        }, 200