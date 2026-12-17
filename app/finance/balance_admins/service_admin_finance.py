from typing import List, Dict

from app.finance.withdrawal_experts.withdrawal_enums import WithdrawalStatus
from app.core.error_handlers.service_error import ServiceError
from app.core.error_handlers.error_code import ErrorCode
from app.finance.balance_admins.repository_balance import BalanceRepository
from app.finance.payment_users.repository_transaction import TransactionRepository
from app.finance.withdrawal_experts.repository_withdrawal import WithdrawalRepository


class AdminFinanceService:

    def __init__(self):
        self.withdrawal_repo = WithdrawalRepository()
        self.balance_repo = BalanceRepository()
        self.transaction_repo = TransactionRepository()

    def get_all_withdrawals(self, status: str = None) -> List[Dict]:
        if status:
            withdrawals = self.withdrawal_repo.get_by_status(status)
        else:
            withdrawals = self.withdrawal_repo.get_by_status(WithdrawalStatus.PENDING)

        return [w.to_dict() for w in withdrawals]

    def process_withdrawal(
            self,
            withdrawal_id: int,
            admin_id: int,
            approve: bool = True,
            rejection_reason: str = None
    ) -> Dict:
        withdrawal = self.withdrawal_repo.get_by_id(withdrawal_id)

        if not withdrawal:
            raise ServiceError(code=ErrorCode.NOT_FOUND)

        if withdrawal.status != WithdrawalStatus.PENDING:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="Запрос уже обработан"
            )

        balance = self.balance_repo.get_by_expert_id(withdrawal.expert_id)

        if approve:
            withdrawal = self.withdrawal_repo.update_status(
                withdrawal_id,
                WithdrawalStatus.COMPLETED
            )

            if balance:
                balance.pending_balance -= withdrawal.amount
                from app import db
                db.session.commit()

            message = f"Вывод {withdrawal.amount} Br одобрен"
        else:
            withdrawal = self.withdrawal_repo.update_status(
                withdrawal_id,
                WithdrawalStatus.REJECTED,
                rejection_reason
            )

            if balance:
                balance.available_balance += withdrawal.amount
                balance.pending_balance -= withdrawal.amount
                from app import db
                db.session.commit()

            message = "Запрос на вывод отклонен"

        return {
            "withdrawal_id": withdrawal.id,
            "status": withdrawal.status,
            "message": message
        }

    def get_all_transactions(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        from app.models.financial_transactions import FinancialTransaction

        transactions = FinancialTransaction.query \
            .order_by(FinancialTransaction.created_at.desc()) \
            .limit(limit) \
            .offset(offset) \
            .all()

        return [t.to_dict() for t in transactions]

    def get_statistics(self) -> Dict:
        from app.models.financial_transactions import FinancialTransaction
        from app.finance.payment_users.transaction_enums import TransactionType, TransactionStatus

        total_payments = FinancialTransaction.query.filter_by(
            transaction_type=TransactionType.PAYMENT,
            status=TransactionStatus.COMPLETED
        ).all()

        total_earnings = FinancialTransaction.query.filter_by(
            transaction_type=TransactionType.EXPERT_EARNING,
            status=TransactionStatus.COMPLETED
        ).all()

        total_admin_fees = FinancialTransaction.query.filter_by(
            transaction_type=TransactionType.ADMIN_FEE,
            status=TransactionStatus.COMPLETED
        ).all()

        return {
            "total_revenue": sum(float(p.amount) for p in total_payments),
            "total_expert_payouts": sum(float(e.amount) for e in total_earnings),
            "total_admin_fees": sum(float(f.amount) for f in total_admin_fees),
            "platform_profit": sum(float(f.amount) for f in total_admin_fees),
            "pending_withdrawals": len(self.withdrawal_repo.get_by_status(WithdrawalStatus.PENDING))
        }