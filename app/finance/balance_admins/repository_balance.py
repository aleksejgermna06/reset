from decimal import Decimal
from typing import Optional

from app import db
from app.models.expert_balances import ExpertBalance


class BalanceRepository:

    @staticmethod
    def get_by_expert_id(expert_id: int) -> Optional[ExpertBalance]:
        return ExpertBalance.query.filter_by(expert_id=expert_id).first()

    @staticmethod
    def create_or_update(balance: ExpertBalance) -> ExpertBalance:
        existing = BalanceRepository.get_by_expert_id(balance.expert_id)
        if existing:
            existing.total_earned = balance.total_earned
            existing.available_balance = balance.available_balance
            existing.pending_balance = balance.pending_balance
            db.session.commit()
            return existing
        else:
            db.session.add(balance)
            db.session.commit()
            return balance

    @staticmethod
    def add_earnings(
            expert_id: int,
            amount: Decimal,
            is_available: bool = True
    ) -> ExpertBalance:
        balance = BalanceRepository.get_by_expert_id(expert_id)

        if not balance:
            balance = ExpertBalance(
                expert_id=expert_id,
                total_earned=Decimal('0'),
                available_balance=Decimal('0')
            )
            db.session.add(balance)

        balance.total_earned += amount
        if is_available:
            balance.available_balance += amount
        else:
            balance.pending_balance += amount

        db.session.commit()
        return balance

    @staticmethod
    def deduct_available(expert_id: int, amount: Decimal) -> ExpertBalance:
        balance = BalanceRepository.get_by_expert_id(expert_id)
        if balance:
            balance.available_balance -= amount
            balance.pending_balance += amount
            db.session.commit()
        return balance