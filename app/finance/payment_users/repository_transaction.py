from typing import Optional, List
from datetime import datetime

from app import db
from app.models.financial_transactions import FinancialTransaction
from app.finance.payment_users.transaction_enums import TransactionType, TransactionStatus


class TransactionRepository:

    @staticmethod
    def create(transaction: FinancialTransaction) -> FinancialTransaction:
        db.session.add(transaction)
        db.session.commit()
        return transaction

    @staticmethod
    def get_by_id(transaction_id: int) -> Optional[FinancialTransaction]:
        return FinancialTransaction.query.get(transaction_id)

    @staticmethod
    def get_by_request_id(request_id: int) -> List[FinancialTransaction]:
        return FinancialTransaction.query.filter_by(
            request_id=request_id
        ).order_by(FinancialTransaction.created_at.desc()).all()

    @staticmethod
    def get_by_expert_id(expert_id: int) -> List[FinancialTransaction]:
        """Получить транзакции эксперта (только expert_earning)"""
        return FinancialTransaction.query.filter(
            FinancialTransaction.expert_id == expert_id,
            FinancialTransaction.transaction_type == 'expert_earning',
            FinancialTransaction.status == 'completed'
        ).order_by(FinancialTransaction.created_at.desc()).all()

    @staticmethod
    def get_payment_by_request(request_id: int) -> Optional[FinancialTransaction]:
        return FinancialTransaction.query.filter_by(
            request_id=request_id,
            transaction_type=TransactionType.PAYMENT
        ).first()

    @staticmethod
    def update_status(
            transaction_id: int,
            status: TransactionStatus,
            paid_at: datetime = None
    ) -> FinancialTransaction:
        transaction = TransactionRepository.get_by_id(transaction_id)
        if transaction:
            transaction.status = status
            if paid_at:
                transaction.paid_at = paid_at
            db.session.commit()
        return transaction

    @staticmethod
    def update_payment_data(
            transaction_id: int,
            payment_id: str,
            payment_url: str
    ) -> FinancialTransaction:
        transaction = TransactionRepository.get_by_id(transaction_id)
        if transaction:
            transaction.payment_id = payment_id
            transaction.payment_url = payment_url
            db.session.commit()
        return transaction