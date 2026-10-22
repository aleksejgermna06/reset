from decimal import Decimal

from sqlalchemy import desc
from app.requests.enums.statuses import ResponseStatus, RequestStatus

from datetime import datetime, timezone
from typing import Optional, Tuple, List, Dict, Any, Union

from injector import inject

from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.models import Diagnosis, RecoveryTracker, Notification
from app.expert.enums.transaction_enums import TransactionStatus, TransactionType
from app.auth.enums.user_role_enum import UserRole
from app.profiles.enums.notification_type_enum import NotificationType
from app.models.expert_response import ExpertResponse
from app.models.request import Request
from app.models.user import User
from app.requests.repository import RequestRepository
from app.auth.user_repository import UserRepository
from app import db
from app.models.treatment_history import TreatmentHistory
from app.tasks.mail_push_sms import EmailService
from app.expert.enums.order_status_filter_enum import OrderStatusFilter
from flask_jwt_extended import get_jwt_identity
from app.tasks.notification_tasks import send_response_notification
import logging

logger = logging.getLogger(__name__)


def get_current_user_id():
    return int(get_jwt_identity())


class ExpertService:
    @inject
    def __init__(self, user_repository: UserRepository, request_repository: RequestRepository):
        self._users = user_repository
        self._requests = request_repository

    def create_response(self, request_id: int, expert: User, cover_letter, price):
        if self._requests.find_expert_response_duplicate(request_id, expert.id):
            raise ServiceError(code=ErrorCode.RESPONSE_ALREADY_SENT)

        new_response = ExpertResponse(
            request_id=request_id,
            expert_id=expert.id,
            cover_letter=cover_letter,
            price=price,
        )

        saved_response = self._requests.add_expert_response(new_response)

        request = self._requests.get_diagnostic_request(request_id)

        if request:
            try:
                send_response_notification.delay(
                    request_id=request_id,
                    expert_id=expert.id,
                    price=float(price) if price else 0,
                    expert_username=expert.username,
                    client_id=request.client_id
                )
                logger.info(f"Celery task scheduled for response {saved_response.id}")
            except Exception as e:
                logger.error(f"Failed to schedule notification task: {e}", exc_info=True)

        return saved_response

    def create_response_as_expert(self, expert_user_id: int, request_id: int, cover_letter, price) -> ExpertResponse:
        user = self._users.find_by_id(expert_user_id)
        if not user or user.role != UserRole.EXPERT:
            raise ServiceError(code=ErrorCode.EXPERT_ONLY)
        elif not user.is_verified:
            raise ServiceError(code=ErrorCode.EXPERT_VERIFIED_ONLY)
        return self.create_response(request_id, user, cover_letter, price)

    def accept_expert_by_response(self, response_id: int, user_id: int) -> ExpertResponse:
        target = self._requests.get_expert_response(response_id)
        if not target:
            raise ServiceError(code=ErrorCode.RESPONSE_NOT_FOUND)
        return self._requests.accept_expert_response(target.request_id, response_id, user_id)


    def get_expert_stats(self, expert_user_id: int) -> Optional[dict]:
        user = self._users.find_by_id(expert_user_id)
        if not user or user.role != UserRole.EXPERT:
            return None

        user_ratings = getattr(user, "ratings_received", [])
        ratings = [r.rating for r in user_ratings]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0

        user_txs = getattr(user, "transactions", [])
        balance = 0
        for t in user_txs:
            if t.status == TransactionStatus.COMPLETED:
                amount = float(t.amount)
                if t.type == TransactionType.INCOME:
                    balance += amount

        return {
                "avg_rating": round(avg_rating, 1),
                "reviews_count": len(ratings),
                "balance": round(balance, 2)
            }

    def get_expert_reviews(self, expert_id: int) -> List[Dict[str, Any]]:
        from app.models.expert_rating import ExpertRating

        ratings = ExpertRating.query.filter_by(expert_id=expert_id).order_by(
            ExpertRating.created_at.desc()
        ).all()

        reviews = []
        for rating in ratings:
            client = self._users.find_by_id(rating.client_id)

            reviews.append({
                "id": rating.id,
                "request_id": rating.request_id,
                "client": {
                    "id": client.id if client else None,
                    "username": client.username if client else "Клиент",
                    "full_name": client.full_name if client else None,
                    "avatar": client.avatar if client else None
                },
                "rating": rating.rating,
                "comment": rating.comment,
                "created_at": rating.created_at.isoformat() if rating.created_at else None
            })

        return reviews

    @staticmethod
    def serialize_response(self, response: ExpertResponse) -> dict:
        expert = response.expert
        stats = self.get_expert_stats(expert.id) if expert else None

        return {
            "id": response.id,
            "request_id": response.request_id,
            "expert": {
                "id": expert.id if expert else None,
                "username": expert.username if expert else None,
                "full_name": expert.full_name if expert else None,
                "avatar": expert.avatar if expert else None,
                "stats": stats,
            },
            "cover_letter": response.cover_letter,
            "price": float(response.price),
            "status": response.status.value if hasattr(response.status, "value") else response.status,
            "created_at": response.created_at.isoformat() if response.created_at else None,
        }


    def update_treatment(self, expert_id: int, request_id: int, comment: str,
                         update_plan: str = None) -> TreatmentHistory:

        request_obj = self._requests.get_by_id(request_id)
        if not request_obj:
            raise ServiceError(code=ErrorCode.REQUEST_NOT_FOUND)

        diagnosis = Diagnosis.query.filter_by(request_id=request_id).first()
        if not diagnosis:
            raise ServiceError(code=ErrorCode.DIAGNOSIS_NOT_FOUND)

        tracker = RecoveryTracker.query.filter_by(diagnosis_id=diagnosis.id).first()

        history = TreatmentHistory(
            diagnosis_id=diagnosis.id,
            client_id=request_obj.client_id,
            tracker_id=tracker.id if tracker else None,
            comment=comment,
            update_plan=update_plan
        )
        db.session.add(history)

        if update_plan:
            diagnosis.treatment_plan = update_plan
            diagnosis.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

        request_obj.status = RequestStatus.IN_PROGRESS

        EmailService.send_diagnosis_email(request_obj.client_id, comment, request_id)

        notification = Notification(
            user_id=request_obj.client_id,
            from_user_id=expert_id,
            message=f"Эксперт обновил план лечения: {comment[:100]}",
            notification_type=NotificationType.EMAIL
        )
        db.session.add(notification)

        db.session.commit()
        return history

    def get_my_orders(
            self,
            expert_id: int,
            status_filter: Optional[Union[str, OrderStatusFilter]] = None,
            date_from: Optional[str] = None,
            date_to: Optional[str] = None,
            page: int = 1,
            per_page: int = 20
        ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Получить заказы эксперта с фильтрацией.

        :param expert_id: ID эксперта
        :param status_filter: Статус заказа (строка или OrderStatusFilter)
        :param date_from: Фильтр по дате создания (от)
        :param date_to: Фильтр по дате создания (до)
        :param page: Номер страницы
        :param per_page: Элементов на странице
        :return: (список заказов, общее количество)
        """
        if status_filter and not isinstance(status_filter, OrderStatusFilter):
            try:
                status_filter = OrderStatusFilter(status_filter.lower())
            except ValueError:
                raise ServiceError(
                    code=ErrorCode.VALIDATION_ERROR,
                    message=f"Invalid status_filter. Allowed: {[f.value for f in OrderStatusFilter]}"
                )
        from sqlalchemy.orm import joinedload
        query = ExpertResponse.query.filter_by(expert_id=expert_id) \
            .options(
            joinedload(ExpertResponse.request)
            .joinedload(Request.client),
            joinedload(ExpertResponse.request)
            .joinedload(Request.photos)
        )

        if status_filter:
            if status_filter == OrderStatusFilter.ACTIVE:
                active_statuses = [
                    RequestStatus.NEW,
                    RequestStatus.PROPOSALS_RECEIVED,
                    RequestStatus.EXPERT_SELECTED,
                    RequestStatus.IN_PROGRESS,
                    RequestStatus.DIAGNOSED,
                    RequestStatus.FOLLOW_UP_NEEDED,
                    RequestStatus.OPEN
                ]
                query = query.join(Request).filter(Request.status.in_(active_statuses))

            elif status_filter == OrderStatusFilter.FINISHED:
                finished_statuses = [
                    RequestStatus.CLOSED,
                    RequestStatus.COMPLETED
                ]
                query = query.join(Request).filter(Request.status.in_(finished_statuses))

            elif status_filter == OrderStatusFilter.IN_PROGRESS:
                query = query.join(Request).filter(
                    Request.status == RequestStatus.IN_PROGRESS
                )

            elif status_filter == OrderStatusFilter.COMPLETED:
                query = query.join(Request).filter(
                    Request.status == RequestStatus.COMPLETED
                )

            elif status_filter == OrderStatusFilter.PENDING:
                query = query.join(Request).filter(
                    Request.status.in_([
                        RequestStatus.NEW,
                        RequestStatus.PROPOSALS_RECEIVED
                    ])
                )

            elif status_filter == OrderStatusFilter.ACCEPTED:
                query = query.join(Request).filter(
                    Request.status == RequestStatus.EXPERT_SELECTED
                )

            elif status_filter == OrderStatusFilter.DIAGNOSED:
                query = query.join(Request).filter(
                    Request.status == RequestStatus.DIAGNOSED
                )

            elif status_filter == OrderStatusFilter.CLOSED:
                query = query.join(Request).filter(Request.status == RequestStatus.CLOSED)

            elif status_filter == OrderStatusFilter.ALL:
                pass

            else:
                if status_filter == OrderStatusFilter.DECLINED:
                    query = query.filter(ExpertResponse.status == ResponseStatus.DECLINED)

        if date_from:
            try:
                dt_from = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
                query = query.join(Request).filter(Request.created_at >= dt_from)
            except ValueError:
                raise ServiceError(code=ErrorCode.VALIDATION_ERROR, message="Invalid date_from format")

        if date_to:
            try:
                dt_to = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
                query = query.join(Request).filter(Request.created_at <= dt_to)
            except ValueError:
                raise ServiceError(code=ErrorCode.VALIDATION_ERROR, message="Invalid date_to format")

        total = query.count()
        responses = query.order_by(desc(ExpertResponse.created_at)) \
            .offset((page - 1) * per_page) \
            .limit(per_page) \
            .all()

        items = [self._serialize_order_response(resp) for resp in responses if resp.request]

        return items, total

    def _serialize_order_response(self, response: ExpertResponse) -> Dict[str, Any]:
        request_obj = response.request
        if not request_obj:
            return {}

        client = User.query.get(request_obj.client_id)
        client_name = client.full_name if client and client.full_name else (client.username if client else "Аноним")

        diagnosis = Diagnosis.query.filter_by(request_id=request_obj.id).first()
        diagnosis_data = None
        tracker_data = None

        if diagnosis:
            diagnosis_data = {
                "id": diagnosis.id,
                "diagnosis_text": diagnosis.diagnosis_text,
                "treatment_plan": diagnosis.treatment_plan,
                "treatment_text": diagnosis.treatment_text,
                "prevention": diagnosis.prevention,
                "recommendation": diagnosis.recommendation,
                "created_at": diagnosis.created_at.isoformat() if diagnosis.created_at else None
            }

            tracker = RecoveryTracker.query.filter_by(diagnosis_id=diagnosis.id).first()
            if tracker:
                tracker_data = {
                    "id": tracker.id,
                    "status": tracker.status,
                    "progress_percent": self._calculate_progress_percent(tracker),
                    "created_at": tracker.created_at.isoformat() if tracker.created_at else None,
                    "updated_at": tracker.updated_at.isoformat() if tracker.updated_at else None
                }

        order_status = self._calculate_order_status(request_obj, response)

        return {
            "id": request_obj.id,
            "description": request_obj.description,
            "care_conditions": request_obj.care_conditions,
            "status": order_status,
            "response_status": response.status.value if hasattr(response.status, "value") else str(response.status),
            "request_status": request_obj.status.value if hasattr(request_obj.status, "value") else str(
                request_obj.status),
            "created_at": request_obj.created_at.isoformat() if request_obj.created_at else None,
            "updated_at": request_obj.updated_at.isoformat() if hasattr(request_obj,
                                                                        'updated_at') and request_obj.updated_at else None,
            "started_at": response.accepted_at.isoformat() if hasattr(response,
                                                                      'accepted_at') and response.accepted_at else None,
            "completed_at": response.completed_at.isoformat() if hasattr(response,
                                                                         'completed_at') and response.completed_at else None,
            "client_id": client.id if client else None,
            "client_name": client_name,
            "client_avatar": client.avatar if client else None,
            "client_email": client.email if client else None,
            "plant_type": getattr(request_obj, 'plant_type', None),
            "urgent": getattr(request_obj, 'urgent', False),
            "photos_count": len(getattr(request_obj, 'photos', [])),
            "has_diagnosis": diagnosis is not None,
            "diagnosis": diagnosis_data,
            "tracker": tracker_data,
            "response": {
                "id": response.id,
                "cover_letter": response.cover_letter,
                "price": float(response.price),
                "status": response.status.value if hasattr(response.status, "value") else str(response.status),
                "created_at": response.created_at.isoformat() if response.created_at else None
            }
        }

    def _calculate_progress_percent(self, tracker) -> int:
        if not tracker:
            return 0

        rules = {
            'completed': lambda: 100,
            'pending': lambda: 0,
            'active': lambda: self._calculate_active_progress(tracker),
        }

        status = getattr(tracker, 'status', 'unknown')
        return rules.get(status, lambda: 0)()

    def _calculate_active_progress(self, tracker) -> int:
        base_progress = 50
        photos_progress = len(tracker.follow_up_photos or []) * 10
        return min(base_progress + photos_progress, 95)

    def _calculate_order_status(self, request, response: ExpertResponse) -> str:
        status_map = {
            (ResponseStatus.PENDING, None): "pending",
            (ResponseStatus.DECLINED, None): "pending",
            (ResponseStatus.ACCEPTED, RequestStatus.OPEN): "accepted",
            (None, RequestStatus.IN_PROGRESS): "in_progress",
            (None, RequestStatus.DIAGNOSED): "diagnosed",
            (None, RequestStatus.COMPLETED): "completed",
            (None, RequestStatus.CLOSED): "closed",
        }

        key = (response.status, request.status)
        if key in status_map:
            return status_map[key]

        key = (response.status, None)
        if key in status_map:
            return status_map[key]

        key = (None, request.status)
        return status_map.get(key, "unknown")


    def get_top_experts(self):
        """Получить топ 5 экспертов"""
        from app.models.user import User
        from app.models.expert_rating import ExpertRating
        from sqlalchemy import func

        subquery = db.session.query(
            ExpertRating.expert_id,
            func.avg(ExpertRating.rating).label('avg_rating')
        ).group_by(ExpertRating.expert_id).subquery()

        experts = db.session.query(
            User.id,
            User.full_name,
            func.coalesce(subquery.c.avg_rating, 0).label('avg_rating')
        ).outerjoin(
            subquery, User.id == subquery.c.expert_id
        ).filter(
            User.role == 'expert'
        ).order_by(
            func.coalesce(subquery.c.avg_rating, 0).desc()
        ).limit(5).all()

        result = [
            {
                'id': expert.id,
                'name': expert.full_name,
                'avg_rating': float(round(expert.avg_rating, 1))
            }
            for expert in experts
        ]

        return result


    def get_all_experts(self):
        """Получить список всех экспертов"""
        from app.models.user import User
        from app.models.expert_response import ExpertResponse
        from app.models.expert_rating import ExpertRating
        from sqlalchemy import func

        experts = User.query.filter_by(role='expert').all()

        result = []
        for expert in experts:
            avg_rating = db.session.query(func.avg(ExpertRating.rating)).filter(
                ExpertRating.expert_id == expert.id
            ).scalar() or 0

            completed_orders = ExpertResponse.query.filter_by(
                expert_id=expert.id
            ).count()

            min_price = db.session.query(func.min(ExpertResponse.price)).filter(
                ExpertResponse.expert_id == expert.id,
                ExpertResponse.status == 'accepted'
            ).scalar() or 0

            if isinstance(avg_rating, Decimal):
                avg_rating = float(avg_rating)
            if isinstance(min_price, Decimal):
                min_price = float(min_price)

            result.append({
                'id': expert.id,
                'name': expert.full_name,
                'avatar': getattr(expert, 'avatar_url', None) or '/static/placeholder.png',
                'specialization': getattr(expert, 'specialization', None) or 'Эксперт',
                'rating': round(avg_rating, 1),
                'reviews_count': ExpertRating.query.filter_by(expert_id=expert.id).count(),
                'completed_orders': completed_orders,
                'price_from': int(min_price)
            })

        result.sort(key=lambda x: x['rating'], reverse=True)

        return result


    def get_public_profile(self, expert_id: int):
        from app.models.user import User
        from app.models.expert_response import ExpertResponse
        from app.models.expert_rating import ExpertRating
        from app.models.request import Request
        from sqlalchemy import func

        expert = User.query.filter_by(id=expert_id, role='expert').first()
        if not expert:
            return None
        rating_result = db.session.query(
                    func.avg(ExpertRating.rating),
                    func.count(ExpertRating.id)
                ).filter(ExpertRating.expert_id == expert_id).first()

        completed_orders = ExpertResponse.query.filter(
                    ExpertResponse.expert_id == expert_id,
                    ExpertResponse.status.in_(['accepted'])
                ).count()

        avg_rating = rating_result[0] or 0
        reviews_count = rating_result[1] or 0

        min_price = db.session.query(func.min(ExpertResponse.price)).filter(
                ExpertResponse.expert_id == expert_id,
                ExpertResponse.status == 'accepted'
            ).scalar() or 0

        if isinstance(avg_rating, Decimal):
            avg_rating = float(avg_rating)
        if isinstance(min_price, Decimal):
            min_price = float(min_price)

        return {
            'id': expert.id,
            'full_name': expert.full_name or expert.username,
            'avatar_url': getattr(expert, 'avatar', None) or '/static/placeholder.png',
            'specialization': 'Эксперт по диагностике растений',
            'experience_years': 1,
            'education': '',
            'about': 'Василий, 39 лет в сфере, дружу с кактусами',
            'rating': round(avg_rating, 1),
            'reviews_count': reviews_count,
            'completed_orders': completed_orders,
            'avg_response_time': self._calculate_avg_response_time(expert_id),
            'price_from': float(min_price),
            'achievements': self._get_expert_achievements(completed_orders, avg_rating)
        }


    def get_public_reviews(self, expert_id: int, page: int = 1, per_page: int = 10):
        """Получить публичные отзывы об эксперте из модели ExpertRating"""
        from app.models.expert_rating import ExpertRating

        query = ExpertRating.query.filter_by(
            expert_id=expert_id
        ).order_by(ExpertRating.created_at.desc())

        total = query.count()
        reviews = query.offset((page - 1) * per_page).limit(per_page).all()

        result = []
        for r in reviews:
            result.append({
                'id': r.id,
                'client_name': r.client.username,
                'client_avatar': getattr(r.client, 'avatar', None) or '/static/placeholder.png',
                'rating': r.rating,
                'comment': r.comment or '',
                'created_at': r.created_at.strftime('%d.%m.%Y'),
                'request_title': 'Заявка',
                'response': None
            })

        return result, total

    def _calculate_avg_response_time(self, expert_id: int) -> str:
        """Рассчитать среднее время ответа из существующих данных"""
        from app.models.expert_response import ExpertResponse
        from app.models.request import Request
        from sqlalchemy import func

        try:
            result = db.session.query(
                func.avg(ExpertResponse.created_at - Request.created_at)
            ).join(Request, ExpertResponse.request_id == Request.id).filter(
                ExpertResponse.expert_id == expert_id,
                ExpertResponse.status == 'accepted'
            ).scalar()

            if result:
                if hasattr(result, 'total_seconds'):
                    total_seconds = result.total_seconds()
                else:
                    total_seconds = float(result)

                hours = total_seconds / 3600
                if hours < 1:
                    minutes = total_seconds / 60
                    return f"{int(minutes)} мин"
                elif hours < 24:
                    return f"{int(hours)} ч"
                else:
                    days = hours / 24
                    return f"{int(days)} д"
        except Exception as e:
            print(f"Error calculating avg response time: {e}")
            pass

        return "~24 ч"

    def _get_expert_achievements(self, completed_orders: int, rating: float) -> list:
        """Получить достижения эксперта на основе статистики"""
        achievements = []

        if completed_orders >= 10:
            achievements.append("🏆 Опытный специалист")
        if completed_orders >= 50:
            achievements.append("⭐ Топ эксперт")
        if completed_orders >= 100:
            achievements.append("👑 Мастер своего дела")
        else:
            achievements.append("Молодой специалист")

        if rating >= 4.8:
            achievements.append("🎖️ Любимец клиентов")
        elif rating >= 4.5:
            achievements.append("🌟 Отличный специалист")

        if completed_orders >= 20 and rating >= 4.5:
            achievements.append("📈 Стабильно высокое качество")

        return achievements
