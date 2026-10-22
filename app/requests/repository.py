from typing import List, Optional, Tuple

from app import db
from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.models import User
from app.requests.enums.statuses import PaymentStatus, RequestStatus, ResponseStatus
from app.models.expert_response import ExpertResponse
from app.models.request import Request
from app.utils.time import utc_now



class RequestRepository:
    def __init__(self):
        self._session = db.session

    def find_by_id(self, user_id: int) -> Optional[User]:
        return self._session.get(User, user_id)

    def create_diagnostic_request(self, user_id: int, description: str, care_conditions: dict) -> Request:
        new_request = Request(
            client_id=user_id,
            status=RequestStatus.NEW,
            description=description,
            care_conditions=care_conditions or {},
            payment_status=PaymentStatus.UNPAID,
            created_at=utc_now(),
            updated_at=utc_now(),
        )
        self._session.add(new_request)
        self._session.commit()
        return new_request

    def get_diagnostic_request(self, request_id: int) -> Optional[Request]:
        return self._session.get(Request, request_id)

    def get_user_requests_page(self, user_id: int, page: int = 1, per_page: int = 10) -> Tuple[List[Request], int]:
        query = self._session.query(Request).filter_by(client_id=user_id)
        total = query.count()
        items: List[Request] = (
            query.order_by(Request.created_at.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
            .all()
        )
        return items, total

    # def list_available_for_expert(self, expert_user_id: int) -> List[Request]:
    #     return (
    #         self._session.query(Request)
    #         .filter(
    #             Request.status == RequestStatus.NEW,
    #             Request.client_id != expert_user_id,
    #         )
    #         .all()
    #     )
    def list_available_for_expert(self, expert_user_id: int, page: int = 1, per_page: int = 10) -> Tuple[
        List[Request], int]:
        query = self._session.query(Request).filter(
            Request.status == RequestStatus.NEW,
            Request.client_id != expert_user_id
        )

        subquery = self._session.query(ExpertResponse.request_id).filter(
            ExpertResponse.expert_id == expert_user_id
        ).subquery()

        query = query.filter(~Request.id.in_(subquery))

        total = query.count()
        items = query.order_by(Request.created_at.desc()) \
            .offset((page - 1) * per_page) \
            .limit(per_page) \
            .all()

        return items, total

    def find_expert_response_duplicate(self, request_id: int, expert_id: int) -> Optional[ExpertResponse]:
        return self._session.query(ExpertResponse).filter_by(request_id=request_id, expert_id=expert_id).first()

    def add_expert_response(self, response: ExpertResponse) -> ExpertResponse:
        self._session.add(response)
        self._session.commit()
        self._session.refresh(response)
        return response

    def get_expert_response(self, response_id: int) -> Optional[ExpertResponse]:
        return self._session.get(ExpertResponse, response_id)

    def accept_expert_response(self, request_id: int, response_id: int, client_user_id: int) -> ExpertResponse:
        diag_request = self.get_diagnostic_request(request_id)
        if not diag_request or diag_request.client_id != client_user_id:
            raise ServiceError(code=ErrorCode.ACCESS_DENIED)

        target_response = self.get_expert_response(response_id)
        if not target_response or target_response.request_id != request_id:
            raise ServiceError(code=ErrorCode.RESPONSE_NOT_FOUND)

        target_response.status = ResponseStatus.ACCEPTED
        for resp in diag_request.responses:
            if resp.id != target_response.id:
                resp.status = ResponseStatus.DECLINED

        diag_request.status = RequestStatus.IN_PROGRESS
        self._session.commit()
        self._session.refresh(target_response)
        return target_response

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()

    def get_by_id(self, request_id: int):
        return self._session.get(Request, request_id)

    def delete_request(self, request_id: int) -> None:
        request = self._session.query(Request).filter_by(id=request_id).first()
        if request:
            self._session.delete(request)
            self._session.commit()