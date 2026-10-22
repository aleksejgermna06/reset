from flask import request
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_restx import Resource
from injector import inject

from app.recommendations.schemas import (
    recommendations_ns,
    feedback_model,
    hybrid_response,
)
from app.recommendations.service import RecommendationService


def _user_id_optional():
    try:
        identity = get_jwt_identity()
        return int(identity) if identity else None
    except Exception:
        return None


@recommendations_ns.route("/hybrid")
class HybridRecommendations(Resource):
    @inject
    def __init__(self, service: RecommendationService, **kwargs):
        super().__init__(**kwargs)
        self._service = service

    @jwt_required(optional=True)
    @recommendations_ns.param("request_id", "ID заявки для контекста", type=int)
    @recommendations_ns.param("session_id", "ID сессии A/B", type=str)
    @recommendations_ns.param("limit", "Лимит на категорию", type=int, default=8)
    @recommendations_ns.response(200, "Hybrid recommendations", hybrid_response)
    def get(self):
        """Гибридные рекомендации: растения, лечение, эксперты, чек-листы."""
        request_id = request.args.get("request_id", type=int)
        session_id = request.args.get("session_id")
        limit = min(request.args.get("limit", 8, type=int), 20)
        return self._service.get_hybrid_recommendations(
            user_id=_user_id_optional(),
            request_id=request_id,
            session_id=session_id,
            limit=limit,
        ), 200


@recommendations_ns.route("/feedback")
class RecommendationFeedbackResource(Resource):
    @inject
    def __init__(self, service: RecommendationService, **kwargs):
        super().__init__(**kwargs)
        self._service = service

    @jwt_required(optional=True)
    @recommendations_ns.expect(feedback_model, validate=True)
    def post(self):
        """Фидбэк для обучения и A/B аналитики."""
        data = request.get_json() or {}
        result = self._service.submit_feedback(
            user_id=_user_id_optional(),
            session_id=data.get("session_id"),
            item_type=data["item_type"],
            item_id=str(data["item_id"]),
            feedback=int(data["feedback"]),
            request_id=data.get("request_id"),
            algorithm=data.get("algorithm"),
            ab_variant=data.get("ab_variant"),
        )
        return {"message": "Feedback recorded", "feedback": result}, 201


@recommendations_ns.route("/admin/refresh")
class RecommendationRefresh(Resource):
    @inject
    def __init__(self, service: RecommendationService, **kwargs):
        super().__init__(**kwargs)
        self._service = service

    @jwt_required()
    def post(self):
        """Переобучить ALS и обновить Redis (admin/expert)."""
        from app.auth.enums.user_role_enum import UserRole
        from app.models.user import User

        uid = _user_id_optional()
        user = User.query.get(uid) if uid else None
        if not user or user.role not in (UserRole.ADMIN, UserRole.EXPERT):
            return {"message": "Forbidden"}, 403
        result = self._service.refresh_models()
        return {"message": "Models refreshed", "result": result}, 200
