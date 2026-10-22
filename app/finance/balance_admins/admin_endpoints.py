from flask_restx import Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask import request

from app.core.role_check import admin_required

from app.finance.balance_admins.service_admin_finance import AdminFinanceService
from app.finance.balance_admins.models_admin import (admin_finance_ns, withdrawal_response_model, transaction_response_model,
                                                     process_withdrawal_model)


@admin_finance_ns.route("/withdrawals")
class AdminWithdrawals(Resource):
    @admin_finance_ns.response(200, "Список запросов", [withdrawal_response_model])
    @jwt_required()
    @admin_required
    def get(self):
        """Получить все запросы на вывод"""
        status = request.args.get("status", "pending")

        service = AdminFinanceService()
        result = service.get_all_withdrawals(status)

        return {"withdrawals": result}, 200


@admin_finance_ns.route("/withdrawals/<int:withdrawal_id>/process")
class AdminProcessWithdrawal(Resource):
    @admin_finance_ns.expect(process_withdrawal_model)
    @admin_finance_ns.response(200, "Запрос обработан")
    @jwt_required()
    @admin_required
    def post(self, withdrawal_id):
        """Обработать запрос на вывод"""
        data = request.get_json() or {}
        admin_id = get_jwt_identity()

        service = AdminFinanceService()
        result = service.process_withdrawal(
            withdrawal_id=withdrawal_id,
            admin_id=admin_id,
            approve=data.get("approve", True),
            rejection_reason=data.get("rejection_reason")
        )

        return result, 200


@admin_finance_ns.route("/transactions")
class AdminTransactions(Resource):
    @admin_finance_ns.response(200, "Все транзакции", [transaction_response_model])
    @jwt_required()
    @admin_required
    def get(self):
        """Получить все транзакции"""
        limit = request.args.get("limit", 100, type=int)
        offset = request.args.get("offset", 0, type=int)

        service = AdminFinanceService()
        result = service.get_all_transactions(limit, offset)

        return {"transactions": result, "total": len(result)}, 200


@admin_finance_ns.route("/statistics")
class AdminFinanceStatistics(Resource):
    @admin_finance_ns.response(200, "Финансовая статистика")
    @jwt_required()
    @admin_required
    def get(self):
        """Получить финансовую статистику"""
        service = AdminFinanceService()
        result = service.get_statistics()

        return result, 200