from flask import request as flask_request
from flask_jwt_extended import jwt_required
from injector import inject
from flask_restx import Resource
from app.uploads.service import UploadService
from app.uploads.schemas import (
    uploads_ns,
    upload_response_model,
)
def get_current_user_id() -> int:
    from flask_jwt_extended import get_jwt_identity
    return int(get_jwt_identity())


@uploads_ns.route("/request/<int:request_id>/upload")
class UploadRequestPhoto(Resource):
    @inject
    def __init__(self, upload_service: UploadService, *args, **kwargs):
        self._service = upload_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @uploads_ns.response(201, "Photo uploaded", upload_response_model)
    def post(self, request_id):
        """Загрузить фото для конкретной заявки"""
        result = self._service.upload_file_for_request(
            user_id=get_current_user_id(),
            request_id=request_id,
            request=flask_request
        )
        return result, 201


@uploads_ns.route("/request/<int:request_id>/photo/<int:photo_id>/main")
class SetMainPhoto(Resource):
    @inject
    def __init__(self, upload_service: UploadService, *args, **kwargs):
        self._service = upload_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    def put(self, request_id, photo_id):
        """Установить фото как главное"""
        result = self._service.set_main_photo(
            photo_id=photo_id,
            user_id=get_current_user_id(),
            request_id=request_id
        )
        return result, 200


@uploads_ns.route("/request/<int:request_id>/photo/<int:photo_id>")
class DeletePhoto(Resource):
    @inject
    def __init__(self, upload_service: UploadService, *args, **kwargs):
        self._service = upload_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    def delete(self, request_id, photo_id):
        """Удалить фото"""
        result = self._service.delete_photo(
            photo_id=photo_id,
            user_id=get_current_user_id(),
            request_id=request_id
        )
        return result, 200


@uploads_ns.route('/request/<int:request_id>/photos/<int:photo_id>/url')
class GetPhotoUrl(Resource):
    @inject
    def __init__(self, upload_service: UploadService, *args, **kwargs):
        self._upload_service = upload_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @uploads_ns.response(200, 'Ссылка на фото получена')
    @uploads_ns.response(403, 'Доступ запрещен')
    @uploads_ns.response(404, 'Фото не найдено')
    def get(self, request_id: int, photo_id: int):
        """Получение публичной ссылки на фото"""
        user_id = get_current_user_id()
        result = self._upload_service.get_photo_url(
            photo_id=photo_id,
            user_id=user_id,
            request_id=request_id
        )
        return result, 200
