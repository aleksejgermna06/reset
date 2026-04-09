from flask import request as flask_request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields
from injector import inject

from app.uploads.service import UploadService
from app.uploads.schemas import presign_upload_body, uploads_ns


@uploads_ns.route("/presign")
class UploadPresign(Resource):
    @inject
    def __init__(self, upload_service: UploadService, *args, **kwargs):
        self._uploads = upload_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @uploads_ns.expect(presign_upload_body, validate=True)
    def post(self):
        data = flask_request.get_json() or {}
        payload = self._uploads.create_presigned_upload(
            user_id=int(get_jwt_identity()),
            filename=data.get("filename"),
            content_type=data.get("content_type"),
        )
        return payload, 200

