from flask_jwt_extended import jwt_required, get_jwt_identity
from flask import request
from app.finance.withdrawal_experts.service_expert_finance import ExpertFinanceService

from flask_restx import Resource
from app.finance.withdrawal_experts.models_expert import (expert_finance_ns, expert_balance_response, withdrawal_response_model,
                                                          withdrawal_request_model, transaction_response_model)


@expert_finance_ns.route("/balance")
class ExpertBalance(Resource):
    @expert_finance_ns.response(200, "Баланс эксперта", expert_balance_response)
    @jwt_required()
    def get(self):
        """Получить баланс эксперта"""
        expert_id = get_jwt_identity()

        service = ExpertFinanceService()
        result = service.get_balance(expert_id)

        return {
            "expert_id": result.expert_id,
            "total_earned": result.total_earned,
            "available_balance": result.available_balance,
            "pending_balance": result.pending_balance,
            "updated_at": result.updated_at
        }, 200


@expert_finance_ns.route("/withdrawals")
class ExpertWithdrawals(Resource):

    @expert_finance_ns.expect(withdrawal_request_model)
    @expert_finance_ns.response(200, "Запрос создан", withdrawal_response_model)
    @jwt_required()
    def post(self):
        """Создать запрос на вывод средств"""
        expert_id = get_jwt_identity()
        data = request.get_json() or {}

        return ExpertFinanceService().create_withdrawal_request(
            expert_id=expert_id,
            amount=data.get("amount"),
            payment_details={
                "bank_name": data.get("bank_name"),
                "account_number": data.get("account_number"),
                "account_holder": data.get("account_holder")
            }
        )


    @expert_finance_ns.response(200, "Список запросов", [withdrawal_response_model])
    @jwt_required()
    def get(self):
        """Получить все запросы на вывод эксперта"""
        expert_id = get_jwt_identity()

        service = ExpertFinanceService()
        result = service.get_withdrawals(expert_id)

        return {"withdrawals": result}, 200


@expert_finance_ns.route("/transactions")
class ExpertTransactions(Resource):
    @expert_finance_ns.response(200, "Транзакции эксперта", [transaction_response_model])
    @jwt_required()
    def get(self):
        """Получить все транзакции эксперта"""
        expert_id = get_jwt_identity()

        service = ExpertFinanceService()
        result = service.get_transactions(expert_id)

        return {"transactions": result}, 200