from flask import request
from flask_jwt_extended import jwt_required
from flask_restx import Resource
from injector import inject

from app.core.role_check import expert_required, client_required, client_only_required
from app.expert.dto import PaginationQuery
from app.expert.enums.order_status_filter_enum import OrderStatusFilter
from app.expert.service import ExpertService, get_current_user_id
from app.requests.mapers import RequestMapper
from app.requests.model import ExpertResponseSchema, RequestListSchema
from app.requests.service import RequestService
from app.expert.schemas import (
    response_input_model,
    response_ns,
    user_model,
    treatment_update_model,
)
from app.expert.schemas import public_profile_model, review_model


@response_ns.route("/<int:request_id>/accept")
class CreateResponse(Resource):
    @inject
    def __init__(self, expert_service: ExpertService, *args, **kwargs):
        self._experts = expert_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @response_ns.expect(response_input_model)
    @response_ns.response(201, "Отклик успешно создан", user_model)
    @response_ns.response(403, "Только эксперты могут оставлять отклики")
    @response_ns.response(400, "Ошибка валидации или дубликат")
    def post(self, request_id):
        data = request.get_json() or {}
        new_response = self._experts.create_response_as_expert(
            expert_user_id=get_current_user_id(),
            request_id=request_id,
            cover_letter=data.get("cover_letter"),
            price=data.get("price"),
        )
        return {
            "id": new_response.id,
            "request_id": new_response.request_id,
            "expert_id": new_response.expert_id,
            "cover_letter": new_response.cover_letter,
            "price": float(new_response.price) if new_response.price else None,
            "status": new_response.status,
            "created_at": new_response.created_at.isoformat() if new_response.created_at else None
        }, 201


@response_ns.route("/available")
class RequestsAvailable(Resource):
    @inject
    def __init__(self, request_service: RequestService, *args, **kwargs):
        self._requests = request_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @response_ns.param('page', 'Номер страницы', type=int, default=1)
    @response_ns.param('per_page', 'Элементов на странице', type=int, default=10)
    def get(self):
        query = PaginationQuery.from_request(request)

        items, total = self._requests.get_available_requests_for_expert(
            user_id=get_current_user_id(),
            page=query.page,
            per_page=query.per_page
        )


        return {
            "items": [RequestMapper.to_available_response(item) for item in items],
            "total": total,
            "page": query.page,
            "per_page": query.per_page,
            "total_pages": (total + query.per_page - 1) // query.per_page if total > 0 else 0
        }, 200


@response_ns.route("/<int:request_id>/treatment")
class UpdateTreatment(Resource):
    @inject
    def __init__(self, expert_service: ExpertService, **kwargs):
        super().__init__(**kwargs)
        self._experts = expert_service

    @jwt_required()
    @response_ns.expect(treatment_update_model, validate=True)
    @response_ns.response(201, "Лечение обновлено")
    @response_ns.response(403, "Только автор диагноза может обновлять лечение")
    @response_ns.response(404, "Заявка или диагноз не найдены")
    def post(self, request_id):
        """Обновить план лечения"""
        data = request.get_json() or {}

        history = self._experts.update_treatment(
            expert_id=get_current_user_id(),
            request_id=request_id,
            comment=data.get('comment'),
            update_plan=data.get('update_plan')
        )

        return {
            "id": history.id,
            "diagnosis_id": history.diagnosis_id,
            "client_id": history.client_id,
            "comment": history.comment,
            "update_plan": history.update_plan,
            "created_at": history.created_at.isoformat()
        }, 200


@response_ns.route("/my/orders")
class ExpertOrders(Resource):
    @inject
    def __init__(self, expert_service: ExpertService, **kwargs):
        super().__init__(**kwargs)
        self._experts = expert_service

    @jwt_required()
    @response_ns.param('page', 'Номер страницы', type=int, default=1)
    @response_ns.param('per_page', 'Элементов на странице', type=int, default=20, required=False)
    @response_ns.param('status', 'Фильтр по статусу',
                       enum=[f.value for f in OrderStatusFilter], required=False)
    @response_ns.param('date_from', 'Дата от', required=False)
    @response_ns.param('date_to', 'Дата до', required=False)
    @response_ns.response(200, "Список заказов эксперта")
    def get(self):
        params = {
            'expert_id': get_current_user_id(),
            'status_filter': request.args.get('status'),
            'date_from': request.args.get('date_from'),
            'date_to': request.args.get('date_to'),
            'page': request.args.get('page', 1, type=int),
            'per_page': min(request.args.get('per_page', 20, type=int), 100)
        }

        items, total = self._experts.get_my_orders(**params)

        return {
            "items": items,
            "total": total,
            "page": params['page'],
            "per_page": params['per_page'],
            "total_pages": (total + params['per_page'] - 1) // params['per_page'],
            "filters_applied": {
                "status": params['status_filter'],
                "date_from": params['date_from'],
                "date_to": params['date_to']
            }
        }, 200


@response_ns.route("/stats")
class ExpertStats(Resource):
    @inject
    def __init__(self, expert_service: ExpertService, **kwargs):
        super().__init__(**kwargs)
        self._experts = expert_service

    @jwt_required()
    @response_ns.response(200, "Статистика эксперта")
    def get(self):
        stats = self._experts.get_expert_stats(expert_user_id=get_current_user_id())
        if stats is None:
            return {"error": "EXPERT_ONLY", "message": "Доступно только экспертам"}, 403
        return {
            "avg_rating": stats["avg_rating"],
            "reviews_count": stats["reviews_count"],
            "balance": stats["balance"]
        }, 200


@response_ns.route("/reviews")
class ExpertReviews(Resource):
    @inject
    def __init__(self, expert_service: ExpertService, **kwargs):
        super().__init__(**kwargs)
        self._experts = expert_service

    @jwt_required()
    @response_ns.response(200, "Список отзывов эксперта")
    def get(self):
        """Получить все отзывы эксперта"""
        expert_id = get_current_user_id()
        reviews = self._experts.get_expert_reviews(expert_id)
        return {
            "reviews": reviews,
            "total": len(reviews)
        }, 200


@response_ns.route('/public/list')
class PublicExpertsList(Resource):
    @inject
    def __init__(self, expert_service: ExpertService, *args, **kwargs):
        self._experts = expert_service
        super().__init__(*args, **kwargs)

    def get(self):
        """Получить список всех экспертов"""
        experts = self._experts.get_all_experts()
        return {'experts': experts}, 200


@response_ns.route('/public/<int:expert_id>')
class PublicExpertProfile(Resource):
    @inject
    def __init__(self, expert_service: ExpertService, *args, **kwargs):
        self._experts = expert_service
        super().__init__(*args, **kwargs)

    @response_ns.response(200, "Публичный профиль эксперта", public_profile_model)
    @response_ns.response(404, "Эксперт не найден")
    def get(self, expert_id):
        """Публичный профиль эксперта (доступен без авторизации)"""
        profile = self._experts.get_public_profile(expert_id)

        return profile, 200


@response_ns.route('/public/<int:expert_id>/reviews')
class PublicExpertReviews(Resource):
    @inject
    def __init__(self, expert_service: ExpertService, *args, **kwargs):
        self._experts = expert_service
        super().__init__(*args, **kwargs)

    @response_ns.param('page', 'Номер страницы', type=int, default=1)
    @response_ns.param('per_page', 'Элементов на странице', type=int, default=10)
    def get(self, expert_id):
        """Получить отзывы об эксперте с пагинацией"""
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 10, type=int), 50)

        reviews, total = self._experts.get_public_reviews(expert_id, page, per_page)

        return {
            'reviews': reviews,
            'total': total,
            'page': page,
            'per_page': per_page,
            'total_pages': (total + per_page - 1) // per_page if total > 0 else 0
        }, 200


@response_ns.route('/public/top/list')
class TopExpertsList(Resource):
    @inject
    def __init__(self, expert_service: ExpertService, *args, **kwargs):
        self._experts = expert_service
        super().__init__(*args, **kwargs)

    def get(self):
        """Получить топ 5 экспертов"""
        experts = self._experts.get_top_experts()
        return {'experts': experts}, 200