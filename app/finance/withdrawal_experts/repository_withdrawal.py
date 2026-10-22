from typing import Optional, List
from decimal import Decimal
from datetime import datetime

from app import db
from app.models.withdrawal_requests import WithdrawalRequest


class WithdrawalRepository:

    @staticmethod
    def create(withdrawal: WithdrawalRequest) -> WithdrawalRequest:
        db.session.add(withdrawal)
        db.session.commit()
        return withdrawal

    @staticmethod
    def get_by_id(withdrawal_id: int) -> Optional[WithdrawalRequest]:
        return WithdrawalRequest.query.get(withdrawal_id)

    @staticmethod
    def get_by_expert_id(expert_id: int) -> List[WithdrawalRequest]:
        return WithdrawalRequest.query.filter_by(
            expert_id=expert_id
        ).order_by(WithdrawalRequest.created_at.desc()).all()

    @staticmethod
    def get_by_status(status: str) -> List[WithdrawalRequest]:
        return WithdrawalRequest.query.filter_by(
            status=status
        ).order_by(WithdrawalRequest.created_at.desc()).all()

    @staticmethod
    def update_status(
            withdrawal_id: int,
            status: str,
            rejection_reason: str = None
    ) -> WithdrawalRequest:
        withdrawal = WithdrawalRepository.get_by_id(withdrawal_id)
        if withdrawal:
            withdrawal.status = status
            withdrawal.processed_at = datetime.utcnow()
            if rejection_reason:
                withdrawal.rejection_reason = rejection_reason
            db.session.commit()
        return withdrawal