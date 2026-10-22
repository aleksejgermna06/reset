from typing import List, Tuple, Any, Dict

from flask_sqlalchemy import SQLAlchemy
from injector import inject

from app.auth.enums.user_role_enum import UserRole
from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.models.request import Request
from app.requests.repository import RequestRepository
from app import db
from app.models.request_photo import RequestPhoto
from app.telegram.service import TelegramService
from app.uploads.service import UploadService
from app.utils.s3_storage import upload_fileobj_to_s3
from app.utils.time import utc_now

from flask import Request as FlaskRequest
from app.requests.model import RequestModel


class PhotoService:
    @inject
    def __init__(self, db: SQLAlchemy, upload_service: UploadService):
        self.db = db
        self.upload_service = upload_service

    def process_photos(self, request_id: int, user_id: int, files=None, json_payload=None):
        from app.tasks.image_analysis import process_request_photo
        photos = []

        if files:
            file_list = files.getlist("photos") or ([files.get("photo")] if files.get("photo") else [])
            for idx, file_obj in enumerate(file_list):
                if not file_obj:
                    continue
                s3_url = upload_fileobj_to_s3(file_obj=file_obj, user_id=user_id, filename=file_obj.filename)

                photo_obj = RequestPhoto(
                    diagnostic_request_id=request_id,
                    s3_url=s3_url,
                    is_main=(idx == 0),
                    uploaded_at=utc_now(),
                    ml_status="pending",
                )
                db.session.add(photo_obj)
                photos.append(photo_obj)

        elif json_payload:
            for idx, item in enumerate(json_payload):

                if isinstance(item, dict):
                    s3_url = item.get("s3_url")
                    is_main = item.get("is_main", idx == 0)
                else:
                    s3_url = item
                    is_main = (idx == 0)

                if not s3_url:
                    continue

                photo_obj = RequestPhoto(
                    diagnostic_request_id=request_id,
                    s3_url=s3_url,
                    is_main=is_main,
                    uploaded_at=utc_now(),
                    ml_status="pending",
                )
                db.session.add(photo_obj)
                photos.append(photo_obj)

        db.session.commit()

        from app.uploads.service import schedule_photo_ml_analysis

        for photo in photos:
            schedule_photo_ml_analysis(photo.id)

        return photos


class RequestService:
    @inject
    def __init__(self, request_repository: RequestRepository, photo_service: PhotoService):
        self._requests = request_repository
        self._photos = photo_service

    def create_request_with_photos(
        self,
        user_id: int,
        description: str | None,
        care_conditions: dict | None,
        files=None,
        json_payload=None,
    ) -> Request:
        if not description:
            raise ServiceError(code=ErrorCode.DESCRIPTION_REQUIRED)

        new_request = self._requests.create_diagnostic_request(
            user_id=user_id,
            description=description,
            care_conditions=care_conditions or {},
        )

        self._photos.process_photos(
            request_id=new_request.id,
            user_id=user_id,
            files=files,
            json_payload=json_payload,
        )
        from app.sockets.service import NotificationService
        NotificationService.notify_new_request(new_request.id, user_id)
        return new_request

    def get_user_requests(self, user_id: int, page: int = 1, per_page: int = 10):
        return self._requests.get_user_requests_page(user_id, page=page, per_page=per_page)

    def get_responses_for_request(self, request_id: int, user_id: int):
        diag_request = self._requests.get_diagnostic_request(request_id)
        if not diag_request:
            raise ServiceError(code=ErrorCode.REQUEST_NOT_FOUND)
        return diag_request.responses

    def get_available_requests_for_expert(self, user_id: int, page: int, per_page: int = 10) -> Tuple[
        List[Dict[str, Any]], int]:
        items, total = self._requests.list_available_for_expert(user_id, page, per_page)
        return items, total

    def create_request_from_flask(self, req: FlaskRequest, user_id: int) -> RequestModel:

        if req.mimetype and req.mimetype.startswith("multipart/"):
            description = req.form.get("description")
            care_conditions = {k: req.form.get(k) for k in ("light", "watering", "soil") if req.form.get(k)}
            files = req.files
            json_payload = None
        else:
            body = req.get_json() or {}
            description = body.get("description")
            care_conditions = body.get("care_conditions", {})
            files = None
            json_payload = body.get("photos", [])

        new_request = self._requests.create_diagnostic_request(
            user_id=user_id,
            description=description,
            care_conditions=care_conditions or {},
        )

        self._photos.process_photos(
            request_id=new_request.id,
            user_id=user_id,
            files=files,
            json_payload=json_payload,
        )

        from app.sockets.service import NotificationService
        NotificationService.notify_new_request(new_request.id, user_id)

        return new_request
        # return self.create_request_with_photos(
        #     user_id=user_id,
        #     description=description,
        #     care_conditions=care_conditions,
        #     files=files,
        #     json_payload=json_payload,
        # )

    def get_diagnostic_request(self, request_id: int) -> Request:
        request_obj = self._requests.get_diagnostic_request(request_id)
        if not request_obj:
            raise ServiceError(code=ErrorCode.REQUEST_NOT_FOUND)
        return request_obj

    def get_request_photos(self, request_id: int, user_id: int) -> List[RequestPhoto]:

        request = Request.query.get(request_id)
        if not request:
            raise ServiceError(
                code=ErrorCode.REQUEST_NOT_FOUND,
                message=f"Request {request_id} not found"
            )

        photos = RequestPhoto.query.filter_by(
            diagnostic_request_id=request_id
        ).order_by(RequestPhoto.uploaded_at).all()

        return photos

    def get_main_photo(self, request_id: int) -> RequestPhoto:

        request = Request.query.get(request_id)
        if not request:
            raise ServiceError(
                code=ErrorCode.REQUEST_NOT_FOUND,
                message=f"Request {request_id} not found"
            )

        main_photo = RequestPhoto.query.filter_by(
            diagnostic_request_id=request_id,
            is_main=True
        ).first()

        if not main_photo:
            main_photo = RequestPhoto.query.filter_by(
                diagnostic_request_id=request_id
            ).first()

            if not main_photo:
                raise ServiceError(
                    code=ErrorCode.PHOTO_NOT_FOUND,
                    message=f"No photos found for request {request_id}"
                )

        return main_photo


    def get_request_for_user(self, request_id: int, user_id: int) -> dict:
        """Получить заявку с проверкой прав доступа и информацией об оплате"""
        from app.models.financial_transactions import FinancialTransaction
        from app.finance.payment_users import TransactionStatus, TransactionType
        from app.requests.enums.statuses import RequestStatus

        request_obj = self.get_diagnostic_request(request_id)

        if not request_obj:
            raise ServiceError(
                code=ErrorCode.REQUEST_NOT_FOUND,
                message=f"Request {request_id} not found"
            )

        user = self._requests.find_by_id(user_id)

        # Проверка прав доступа
        if user.role in [UserRole.EXPERT, UserRole.ADMIN]:
            # Эксперты и админы видят всё
            pass

        # Проверяем статус оплаты
        payment = FinancialTransaction.query.filter_by(
            request_id=request_id,
            transaction_type=TransactionType.PAYMENT,
            status=TransactionStatus.COMPLETED
        ).first()

        # Находим принятый отклик
        accepted_response = None
        if request_obj.responses:
            for resp in request_obj.responses:
                if hasattr(resp, 'status') and resp.status == 'accepted':
                    accepted_response = resp
                    break

        # Формируем ответ
        result = {
            "id": request_obj.id,
            "description": request_obj.description,
            "status": request_obj.status.value if hasattr(request_obj.status, 'value') else request_obj.status,
            "care_conditions": request_obj.care_conditions,
            "created_at": request_obj.created_at.isoformat() if request_obj.created_at else None,
            "client_id": request_obj.client_id,
            "payment_status": request_obj.payment_status.value if hasattr(request_obj.payment_status,
                                                                          'value') else request_obj.payment_status,
        }

        # Добавляем информацию об оплате
        if accepted_response:
            result["selected_price"] = float(accepted_response.price) if hasattr(accepted_response, 'price') else None
            result["selected_expert_id"] = accepted_response.expert_id
            result["selected_expert_name"] = accepted_response.expert.username if accepted_response.expert else None
        else:
            result["selected_price"] = None
            result["selected_expert_id"] = None
            result["selected_expert_name"] = None

        # Флаги для фронта
        if request_obj.status == RequestStatus.EXPERT_SELECTED:
            if payment:
                result["requires_payment"] = False
                result["is_paid"] = True
            else:
                result["requires_payment"] = True
                result["is_paid"] = False
        else:
            result["requires_payment"] = False
            result["is_paid"] = bool(payment)

        return result

    def _build_request_response(self, request: Request, user_id: int) -> dict:
        """Построить ответ с информацией о заявке и оплате"""
        from app.models.financial_transactions import FinancialTransaction
        from app.finance.payment_users import TransactionStatus, TransactionType
        from app.requests.enums.statuses import RequestStatus

        # Проверяем статус оплаты через финансовые транзакции
        payment = FinancialTransaction.query.filter_by(
            request_id=request.id,
            transaction_type=TransactionType.PAYMENT,
            status=TransactionStatus.COMPLETED
        ).first()

        # ✅ Используем только существующие поля
        result = {
            "id": request.id,
            "description": request.description,
            "status": request.status.value if hasattr(request.status, 'value') else request.status,
            "care_conditions": request.care_conditions,
            "created_at": request.created_at.isoformat() if request.created_at else None,
            "client_id": request.client_id,
            "payment_status": request.payment_status.value if hasattr(request.payment_status,
                                                                      'value') else request.payment_status,
        }

        # ✅ Определяем, требуется ли оплата (на основе payment_status и статуса заявки)
        if request.status == RequestStatus.EXPERT_SELECTED:
            # Проверяем есть ли успешная оплата через financial_transactions
            if payment:
                result["requires_payment"] = False
                result["is_paid"] = True
            else:
                result["requires_payment"] = True
                result["is_paid"] = False
        else:
            result["requires_payment"] = False
            result["is_paid"] = bool(payment)

        # ✅ Добавляем цену из отклика (если нужно, ищем accepted response)
        accepted_response = None
        if request.responses:
            for resp in request.responses:
                if hasattr(resp, 'status') and resp.status == 'accepted':
                    accepted_response = resp
                    break

        if accepted_response:
            result["selected_price"] = float(accepted_response.price) if hasattr(accepted_response, 'price') else None
            result["selected_expert_id"] = accepted_response.expert_id if hasattr(accepted_response,
                                                                                  'expert_id') else None
        else:
            result["selected_price"] = None
            result["selected_expert_id"] = None

        return result

    def approve_response(self, response_id: int, user_id: int) -> dict:
        from app.models.expert_response import ExpertResponse
        from app.requests.enums.statuses import ResponseStatus, RequestStatus
        from app.models.financial_transactions import FinancialTransaction
        from app.finance.payment_users import TransactionStatus, TransactionType
        from app.finance.payment_users import TransactionRepository
        from app.run import socketio
        from app.models.notification import Notification
        from app.profiles.enums.notification_type_enum import NotificationType
        import logging

        logger = logging.getLogger(__name__)

        response = ExpertResponse.query.get(response_id)
        if not response:
            raise ServiceError(code=ErrorCode.RESPONSE_NOT_FOUND)

        request = self._requests.get_diagnostic_request(response.request_id)
        if not request:
            raise ServiceError(code=ErrorCode.REQUEST_NOT_FOUND)

        if request.client_id != user_id:
            raise ServiceError(code=ErrorCode.ACCESS_DENIED)

        if request.status == RequestStatus.CLOSED:
            raise ServiceError(code=ErrorCode.REQUEST_ALREADY_CLOSED)

        accepted_response = ExpertResponse.query.filter_by(
            request_id=request.id,
            status=ResponseStatus.ACCEPTED
        ).first()

        if accepted_response:
            raise ServiceError(code=ErrorCode.EXPERT_ALREADY_SELECTED)

        response.status = ResponseStatus.ACCEPTED

        for other_response in request.responses:
            if other_response.id != response_id and other_response.status == ResponseStatus.PENDING:
                other_response.status = ResponseStatus.DECLINED

        request.status = RequestStatus.EXPERT_SELECTED

        db.session.commit()

        transaction = FinancialTransaction(
            request_id=request.id,
            user_id=user_id,
            expert_id=response.expert_id,
            amount=response.price,
            transaction_type=TransactionType.PAYMENT,
            status=TransactionStatus.PENDING
        )

        repo = TransactionRepository()
        saved_transaction = repo.create(transaction)

        try:
            notification_expert = Notification(
                to_user_id=response.expert_id,
                from_user_id=user_id,
                message=f"🎉 Вас выбрали экспертом для заявки #{request.id}! Ожидайте оплаты от клиента.",
                notification_type=NotificationType.IN_APP,
                is_read=False
            )
            db.session.add(notification_expert)
            db.session.flush()

            socketio.emit('new_notification', {
                'id': notification_expert.id,
                'message': notification_expert.message,
                'type': 'expert_selected',
                'request_id': request.id,
                'expert_id': response.expert_id,
                'price': float(response.price),
                'created_at': notification_expert.created_at.isoformat() if notification_expert.created_at else None
            }, room=f'user_{response.expert_id}')

            logger.info(f"Expert selected notification sent to expert {response.expert_id} for request {request.id}")

            telegram_title = "🎉 Вас выбрали экспертом!"
            telegram_message = f"Клиент выбрал вас для работы\n\n💰 Сумма: {float(response.price)} ₽\n📋 Заявка #{request.id}"

            telegram_success = TelegramService.send_to_user(
                user_id=response.expert_id,
                title=telegram_title,
                message=telegram_message
            )

            if telegram_success:
                logger.info(f"✅ Telegram notification sent to expert {response.expert_id}")
            else:
                logger.info(f"⚠️ Telegram not connected for expert {response.expert_id}")

        except Exception as e:
            logger.error(f"Failed to send expert selection notification: {e}")

        try:
            notification_client = Notification(
                to_user_id=user_id,
                from_user_id=response.expert_id,
                message=f"💳 Эксперт выбран! Для продолжения необходимо оплатить услугу в размере {float(response.price)} ₽.",
                notification_type=NotificationType.IN_APP,
                is_read=False
            )
            db.session.add(notification_client)
            db.session.flush()

            socketio.emit('new_notification', {
                'id': notification_client.id,
                'message': notification_client.message,
                'type': 'payment_required',
                'request_id': request.id,
                'price': float(response.price),
                'expert_id': response.expert_id,
                'expert_name': response.expert.username,
                'created_at': notification_client.created_at.isoformat() if notification_client.created_at else None
            }, room=f'user_{user_id}')

            logger.info(f"Payment required notification sent to client {user_id} for request {request.id}")

        except Exception as e:
            logger.error(f"Failed to send payment required notification: {e}")

        db.session.commit()

        return {
            "message": "Эксперт успешно выбран. Для продолжения необходимо оплатить услугу.",
            "request_id": request.id,
            "response_id": response.id,
            "expert_id": response.expert_id,
            "expert_name": response.expert.username,
            "price": float(response.price),
            "status": request.status.value if hasattr(request.status, 'value') else request.status,
            "payment_status": request.payment_status.value if hasattr(request.payment_status,
                                                                      'value') else request.payment_status,
            "requires_payment": True,
            "transaction_id": saved_transaction.id
        }

    def delete_request(self, request_id: int, user_id: int):
        request_obj = self.get_diagnostic_request(request_id)

        if request_obj.client_id != user_id:
            raise ServiceError(
                code=ErrorCode.FORBIDDEN,
                message="You don't have access to this request"
            )
        self._requests.delete_request(request_id)
        return {
            "message": "request deleted",
        }