from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Resource
from injector import inject

from app.requests.service import RequestService
from app.requests.schemas import (
    requests_ns,
    create_request_body,
    photo_swagger_model,
    request_swagger_model
)
from app.requests.mapers import RequestMapper
from app.core.rate_limit_decorator import rate_limit

def get_current_user_id():
    return int(get_jwt_identity())


@requests_ns.route("")
class RequestsCollection(Resource):
    @inject
    def __init__(self, request_service: RequestService, *args, **kwargs):
        self._requests = request_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @requests_ns.expect(create_request_body)
    @requests_ns.response(201, "Request created", request_swagger_model)
    def post(self):
        result = self._requests.create_request_from_flask(request, get_current_user_id())
        return RequestMapper.to_response(result), 201

    @jwt_required()
    @requests_ns.param('page', 'Page number', type=int, default=1)
    @requests_ns.response(200, "Success", request_swagger_model)
    def get(self):
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 10))
        items, total = self._requests.get_user_requests(get_current_user_id(), page, per_page)
        return RequestMapper.to_list_response(items, total, page, per_page), 200

@requests_ns.route('/delete/<int:request_id>')
class RequestResource(Resource):
    @inject
    def __init__(self, request_service: RequestService, *args, **kwargs):
        self._requests = request_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @requests_ns.response(200, "Заявка удалена")
    @requests_ns.response(403, "Нет доступа")
    @requests_ns.response(404, "Заявка не найдена")
    def delete(self, request_id):
        user_id = get_current_user_id()
        result = self._requests.delete_request(request_id, user_id)
        return result, 200


@requests_ns.route("/<int:request_id>/photos")
class RequestPhotos(Resource):
    @inject
    def __init__(self, request_service: RequestService, *args, **kwargs):
        self._request_service = request_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @requests_ns.response(200, "Success", [photo_swagger_model])
    def get(self, request_id: int):
        user_id = get_current_user_id()

        photos = self._request_service.get_request_photos(
            request_id=request_id,
            user_id=user_id
        )

        return RequestMapper.to_photos_list_response(photos,request_id), 200


@requests_ns.route("/<int:request_id>/photos/main")
class RequestMainPhoto(Resource):
    @inject
    def __init__(self, request_service: RequestService, *args, **kwargs):
        self._request_service = request_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @requests_ns.response(200, "Success", photo_swagger_model)
    @requests_ns.response(403, "Нет доступа к заявке")
    @requests_ns.response(404, "Заявка или фото не найдены")
    def get(self, request_id: int):
        photo = self._request_service.get_main_photo(
            request_id=request_id
        )

        return RequestMapper.to_photo_response(photo), 200


@requests_ns.route("/<int:request_id>")
class UserRequestDetail(Resource):
    @inject
    def __init__(self, request_service: RequestService, *args, **kwargs):
        self._request_service = request_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    def get(self, request_id):
        """Получить детали заявки для пользователя"""
        user_id = get_jwt_identity()

        result = self._request_service.get_request_for_user(request_id, user_id)

        return result, 200


@requests_ns.route("/<int:request_id>/responses")
class GetRequestResponses(Resource):
    @inject
    def __init__(self, request_service: RequestService, *args, **kwargs):
        self._responses = request_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @requests_ns.response(200, "Список откликов")
    @requests_ns.response(403, "Нет доступа к этой заявке")
    @requests_ns.response(404, "Заявка не найдена")
    def get(self, request_id):
        current_user_id = get_current_user_id()

        responses = self._responses.get_responses_for_request(
            request_id=request_id,
            user_id=current_user_id
        )

        return {
            "responses": [
                {
                    "id": i.id,
                    "request_id": i.request_id,
                    "expert": {
                        "id": i.expert_id,
                        "username": i.expert.username,
                        "full_name": i.expert.full_name
                    },
                    "cover_letter": i.cover_letter,
                    "price": float(i.price),
                    "status": i.status_value,
                    "created_at": i.created_at.isoformat() if i.created_at else None
                }
                for i in responses
            ]
        }, 200


@requests_ns.route('/<int:response_id>/approve')
class ApproveResponse(Resource):
    @inject
    def __init__(self, request_service: RequestService, *args, **kwargs):
        self._requests = request_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    def post(self, response_id):
        current_user_id = get_current_user_id()

        result = self._requests.approve_response(
            response_id=response_id,
            user_id=current_user_id
        )

        return result, 200

@requests_ns.route("/<int:request_id>")
class UserRequestDetail(Resource):
    @inject
    def __init__(self, request_service: RequestService, *args, **kwargs):
        self._requests = request_service
        super().__init__(*args, **kwargs)
    @jwt_required()
    def get(self, request_id):
        user_id = get_jwt_identity()
        service = RequestService()
        result = service.get_request_for_user(request_id, user_id)
        return result, 200