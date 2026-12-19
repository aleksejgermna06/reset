from typing import List, Dict
from app.core.error_handlers.service_error import ServiceError
from app.core.error_handlers.error_code import ErrorCode
from app.finance.payment_users.repository_transaction import TransactionRepository
from app.models import Request
from app.models.financial_transactions import FinancialTransaction


class TransactionService:

    def __init__(self):
        self.repo = TransactionRepository()

    def get_transactions_for_request(self, request_id: int, user_id: int) -> List[Dict]:

        request = self.repo.get_by_id(request_id)
        if not request:
            raise ServiceError(
                code=ErrorCode.NOT_FOUND,
                message=f"Request {request_id} not found"
            )

        self._check_access(request, user_id)

        transactions = self.repo.get_by_request_id(request_id)

        return [self._to_dto(t) for t in transactions]

    def _check_access(self, request: Request, user_id: int) -> None:
        if request.client_id == user_id:
            return

        from app.models.expert_response import ExpertResponse
        is_expert = ExpertResponse.query.filter_by(
            request_id=request.id,
            expert_id=user_id,
            status="accepted"
        ).first()

        if is_expert:
            return

        raise ServiceError(
            code=ErrorCode.FORBIDDEN,
            message=f"User {user_id} has no access to request {request.id}"
        )

    def _to_dto(self, transaction: FinancialTransaction) -> Dict:
        return {
            "id": transaction.id,
            "request_id": transaction.request_id,
            "amount": float(transaction.amount) if transaction.amount else 0,
            "status": transaction.status,
            "transaction_type": transaction.transaction_type,
            "created_at": transaction.created_at.isoformat() if transaction.created_at else None,
            "paid_at": transaction.paid_at.isoformat() if transaction.paid_at else None
        }