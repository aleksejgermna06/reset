from flask import request
from flask_jwt_extended import jwt_required
from flask_restx import Resource
from injector import inject
from pydantic import ValidationError

from app.expert_moderation.dto import ApplyExpertDTO
from app.expert_moderation.service import ExpertModerationService, get_current_user_id
from app.expert_moderation.schemas import (
    moderation_ns,
    moderation_action_model,
    apply_expert_model,
)


@moderation_ns.route("/expert/apply")
class ApplyForExpert(Resource):
    @inject
    def __init__(self, service: ExpertModerationService, **kwargs):
        self._service = service
        super().__init__(**kwargs)

    @jwt_required()
    @moderation_ns.expect(apply_expert_model)
    def post(self):
        """Подать заявку на статус эксперта (сопроводительное обязательно)"""
        try:
            dto = ApplyExpertDTO.from_request(request)
        except ValidationError:
            return {
                "message": "Сопроводительное письмо обязательно: от 30 до 1000 символов"
            }, 400

        return self._service.apply_for_expert(
            user_id=get_current_user_id(),
            note=dto.note
        ), 201


@moderation_ns.route("/expert/my-application")
class MyExpertApplication(Resource):
    @inject
    def __init__(self, service: ExpertModerationService, **kwargs):
        self._service = service
        super().__init__(**kwargs)

    @jwt_required()
    def get(self):
        """Последняя заявка текущего пользователя (или null)"""
        return self._service.get_my_application(user_id=get_current_user_id()), 200


@moderation_ns.route("/admin/applications")
class AdminApplicationsList(Resource):
    @inject
    def __init__(self, service: ExpertModerationService, **kwargs):
        self._service = service
        super().__init__(**kwargs)

    @jwt_required()
    def get(self):
        """Список заявок на эксперта"""
        status = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)

        return self._service.get_applications(
            admin_id=get_current_user_id(),
            status=status,
            page=page,
            per_page=per_page
        ), 200


@moderation_ns.route("/admin/applications/<int:application_id>")
class AdminProcessApplication(Resource):
    @inject
    def __init__(self, service: ExpertModerationService, **kwargs):
        self._service = service
        super().__init__(**kwargs)

    @jwt_required()
    @moderation_ns.expect(moderation_action_model)
    def post(self, application_id):
        """Подтвердить/отклонить заявку"""
        data = request.get_json() or {}

        return self._service.process_application(
            application_id=application_id,
            admin_id=get_current_user_id(),
            status=data.get('status'),
            reason=data.get('reason')
        ), 200