from decimal import Decimal
from typing import Dict, List
from datetime import datetime
from app.finance.dto import ExpertBalanceDTO
from app.finance.balance_admins.repository_balance import BalanceRepository
from app.finance.payment_users.repository_transaction import TransactionRepository
from app.finance.withdrawal_experts.repository_withdrawal import WithdrawalRepository
from app.models.financial_transactions import FinancialTransaction
from app.finance.payment_users.transaction_enums import TransactionType, TransactionStatus


class ExpertFinanceService:

    def __init__(self):
        self.balance_repo = BalanceRepository()
        self.transaction_repo = TransactionRepository()
        self.withdrawal_repo = WithdrawalRepository()

    def get_balance(self, expert_id: int) -> ExpertBalanceDTO:
        balance = self.balance_repo.get_by_expert_id(expert_id)

        if not balance:
            return ExpertBalanceDTO(
                expert_id=expert_id,
                total_earned=0.0,
                available_balance=0.0,
                pending_balance=0.0,
                updated_at=None
            )

        return ExpertBalanceDTO(
            expert_id=balance.expert_id,
            total_earned=float(balance.total_earned),
            available_balance=float(balance.available_balance),
            pending_balance=float(balance.pending_balance),
            updated_at=balance.updated_at.isoformat() if balance.updated_at else None
        )

    def credit_expert(self, expert_id: int, amount: Decimal, request_id: int) -> None:
        if not amount or amount <= 0:
            return

        self.balance_repo.add_earnings(expert_id, amount, is_available=True)

        earning_transaction = FinancialTransaction(
            request_id=request_id,
            user_id=expert_id,
            expert_id=expert_id,
            amount=amount,
            transaction_type=TransactionType.EXPERT_EARNING,
            status=TransactionStatus.COMPLETED,
            paid_at=datetime.utcnow(),
            metadata={"source": "payment_completion"}
        )
        self.transaction_repo.create(earning_transaction)

    def create_withdrawal_request(self, expert_id: int, amount: float, payment_details: dict) -> dict:
        """Создать запрос на вывод средств"""
        from app.models.withdrawal_requests import WithdrawalRequest
        from app.core.error_handlers.service_error import ServiceError
        from app.core.error_handlers.error_code import ErrorCode
        from app import db

        if not amount or amount <= 0:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="Amount must be greater than 0"
            )

        min_amount = 500.0
        if amount < min_amount:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message=f"Минимальная сумма вывода: {min_amount:.0f} Br"
            )

        details = payment_details or {}
        if not all(str(details.get(k) or "").strip() for k in ("bank_name", "account_number", "account_holder")):
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="Укажите банк, номер счёта и владельца счёта"
            )

        balance_obj = self.balance_repo.get_by_expert_id(expert_id)
        available_balance = float(balance_obj.available_balance) if balance_obj else 0.0

        if available_balance < amount:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message=f"Недостаточно средств. Доступно: {available_balance}, запрошено: {amount}"
            )

        if balance_obj:
            self.balance_repo.deduct_available(expert_id, amount)

        withdrawal = WithdrawalRequest(
            expert_id=expert_id,
            amount=amount,
            status="pending",
            payment_details=payment_details
        )

        db.session.add(withdrawal)
        db.session.commit()

        return {
            "id": withdrawal.id,
            "expert_id": withdrawal.expert_id,
            "amount": float(withdrawal.amount),
            "status": withdrawal.status,
            "payment_details": withdrawal.payment_details,
            "created_at": withdrawal.created_at.isoformat() if withdrawal.created_at else None,
            "processed_at": withdrawal.processed_at.isoformat() if withdrawal.processed_at else None,
            "rejection_reason": withdrawal.rejection_reason
        }

    def get_transactions(self, expert_id: int) -> List[Dict]:
        transactions = self.transaction_repo.get_by_expert_id(expert_id)
        return [t.to_dict() for t in transactions]

    def get_withdrawals(self, expert_id: int) -> List[Dict]:
        withdrawals = self.withdrawal_repo.get_by_expert_id(expert_id)
        return [w.to_dict() for w in withdrawals]