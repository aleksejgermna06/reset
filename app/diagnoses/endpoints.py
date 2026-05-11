from flask import request
from flask_jwt_extended import jwt_required
from flask_restx import Resource
from injector import inject

from app.diagnoses.service import DiagnosisService
from app.diagnoses.schemas import (
    diagnoses_ns,
    diagnosis_response_model,
    request_with_diagnosis_model,
    follow_up_input_model,
    recovery_tracker_model,
    diagnoses_list_model, complete_tracker_model
)
from app.diagnoses.repository import get_current_user_id
from app.expert.dto import DiagnosisInput
from app.expert.schemas import diagnosis_input_model


@diagnoses_ns.route("/requests/<int:request_id>/diagnosis")
class GetDiagnosis(Resource):
    @inject
    def __init__(self, diagnosis_service: DiagnosisService, **kwargs):
        super().__init__(**kwargs)
        self._service = diagnosis_service

    @jwt_required()
    @diagnoses_ns.response(200, "Диагноз получен", diagnosis_response_model)
    def get(self, request_id):
        """Просмотр диагноза конкретной заявки"""
        result = self._service.get_diagnosis_by_request(
            request_id=request_id,
        )
        return result, 200

    @jwt_required()
    @diagnoses_ns.expect(diagnosis_input_model, validate=True)
    @diagnoses_ns.response(201, "Диагноз успешно отправлен")
    def post(self, request_id):
        """Отправка диагноза"""
        body = DiagnosisInput.from_request(request)
        diagnosis = self._service.send_diagnosis(
            expert_id=get_current_user_id(),
            request_id=request_id,
            data=body
        )

        return {
            "message": "Diagnosis sent successfully",
            "diagnosis_id": diagnosis.id
        }, 201


@diagnoses_ns.route("/requests/<int:request_id>")
class RequestDetails(Resource):
    @inject
    def __init__(self, diagnosis_service: DiagnosisService, **kwargs):
        super().__init__(**kwargs)
        self._service = diagnosis_service

    @jwt_required()
    @diagnoses_ns.response(200, "Детали заявки", request_with_diagnosis_model)
    def get(self, request_id):
        """Полная информация о конкретной заявке (полная история)"""
        result = self._service.get_request_with_details(
            request_id=request_id,
            user_id=get_current_user_id()
        )

        return result, 200

@diagnoses_ns.route("/requests/<int:request_id>/follow-up")
class CreateFollowUp(Resource):
    @inject
    def __init__(self, diagnosis_service: DiagnosisService, **kwargs):
        super().__init__(**kwargs)
        self._service = diagnosis_service

    @jwt_required()
    @diagnoses_ns.expect(follow_up_input_model)
    @diagnoses_ns.response(200, "Трекер обновлен", recovery_tracker_model)
    def post(self, request_id):
        data = request.get_json() or {}

        result = self._service.create_or_update_follow_up(
            request_id=request_id,
            user_id=get_current_user_id(),
            photos=data.get("photos", []),
            comment=data.get("comment")
        )

        return result, 200


@diagnoses_ns.route("/my-diagnoses")
class MyDiagnoses(Resource):
    @inject
    def __init__(self, diagnosis_service: DiagnosisService, **kwargs):
        super().__init__(**kwargs)
        self._service = diagnosis_service

    @jwt_required()
    @diagnoses_ns.param('page', 'Номер страницы', type=int, default=1)
    @diagnoses_ns.param('per_page', 'Элементов на странице', type=int, default=20)
    @diagnoses_ns.response(200, "Список диагнозов", diagnoses_list_model)
    def get(self):
        """Мои диагнозы (коротко и с пагинацией)"""
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 20, type=int), 100)

        result = self._service.get_user_diagnoses(
            user_id=get_current_user_id(),
            page=page,
            per_page=per_page
        )

        return result, 200


@diagnoses_ns.route("/trackers/<int:tracker_id>/complete")
class CompleteTracker(Resource):
    @inject
    def __init__(self, diagnosis_service: DiagnosisService, **kwargs):
        super().__init__(**kwargs)
        self._service = diagnosis_service

    @jwt_required()
    @diagnoses_ns.expect(complete_tracker_model)
    @diagnoses_ns.response(200, "Трекер завершен")
    def post(self, tracker_id):
        """Завершение трекера (эксперт без оценки, клиент с оценкой)"""
        data = request.get_json() or {}

        result = self._service.complete_tracker(
            tracker_id=tracker_id,
            user_id=get_current_user_id(),
            rating=data.get("rating"),
            comment=data.get("comment")
        )

        return {
            "message": "Tracker completed successfully",
            "tracker": result
        }, 200


@diagnoses_ns.route("/trackers/<int:tracker_id>/comments")
class CommentTracker(Resource):
    @inject
    def __init__(self, diagnosis_service: DiagnosisService, **kwargs):
        super().__init__(**kwargs)
        self._service = diagnosis_service

    @jwt_required()
    @diagnoses_ns.expect(complete_tracker_model)
    @diagnoses_ns.response(200, "Отзыв отправлен")
    def post(self, tracker_id):
        """Оставить комментарий к закрытой заявке"""
        data = request.get_json() or {}
        result = self._service.comment_tracker(
            tracker_id=tracker_id,
            user_id=get_current_user_id(),
            rating=data.get("rating"),
            comment=data.get("comment")
        )
        return result, 200

@diagnoses_ns.route("/requests/<int:request_id>/download-pdf")
class DownloadDiagnosisPDF(Resource):
    @inject
    def __init__(self, diagnosis_service: DiagnosisService, **kwargs):
        super().__init__(**kwargs)
        self._service = diagnosis_service

    @jwt_required()
    @diagnoses_ns.response(200, "Диагноз в формате PDF готов")
    def get(self, request_id):
        """Скачать диагноз в формате PDF"""
        result = self._service.download_diagnosis_pdf(request_id=request_id)
        return result