import os
from typing import Any, Dict, List, Optional, Tuple

import json

from flask import current_app, request as flask_request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields

from app import db
from app.models.request_photo import RequestPhoto
from app.models.diagnostic_request import DiagnosticRequest
from app.tasks.image_analysis import process_request_photo
from app.utils.time import utc_now

from app.utils.s3_storage import upload_fileobj_to_s3

from app.models.enums import PaymentStatus, PhotoMlStatus, RequestStatus
from app.schemas.requests import CreateRequestJsonBody
from app.schemas.validation import format_validation_error
from pydantic import ValidationError
requests_ns = Namespace("requests", description="Заявки на диагностику")


create_request_body = requests_ns.model(
    "CreateRequest",
    {
        "description": fields.String(required=False, description="Описание симптомов"),
        "care_conditions": fields.Raw(required=False, description="Условия ухода (свет, полив, грунт)"),
        "photos": fields.List(
            fields.Raw,
            required=False,
            description="Список фото. В multipart — реальные файлы, в JSON — объекты с `s3_url` (s3://... или http(s)://...) и опционально `is_main`.",
        ),
    },
)


def _parse_care_conditions(raw: Any) -> Dict[str, Any]:
    if raw is None:
        return {}
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        if not raw.strip():
            return {}
        try:
            return json.loads(raw)
        except Exception:
            return {"text": raw}
    return {"value": raw}


def _get_user_id() -> int:
    return int(get_jwt_identity())

def _save_multipart_photo(file_storage, request_id: int, index: int, user_id: int) -> RequestPhoto:
    if not file_storage:
        raise ValueError("Empty photo")

    try:
        s3_url = upload_fileobj_to_s3(
            file_obj=file_storage,
            user_id=user_id,
            filename=file_storage.filename
        )
    except Exception as e:
        raise RuntimeError(f"Failed to upload to S3: {e}")

    return RequestPhoto(
        request_id=request_id,
        s3_url=s3_url,
        thumbnail_url=None,
        is_main=(index == 0),
        uploaded_at=utc_now(),
        ml_status="pending",
    )


@requests_ns.route("")
class RequestsCollection(Resource):
    @jwt_required()
    @requests_ns.expect(create_request_body, validate=False)
    def post(self):
        user_id = _get_user_id()

        current_app.logger.info(f"Form data: {flask_request.form}")
        current_app.logger.info(f"Files: {flask_request.files}")

        upload_dir = current_app.config.get(
            "UPLOAD_DIR",
            os.path.join(os.path.dirname(__file__), "..", "..", "uploads"),
        )

        description = None
        care_conditions = {}
        photos_payload: Optional[List[Dict[str, Any]]] = None
        created_from_multipart = False

        if flask_request.mimetype and flask_request.mimetype.startswith("multipart/"):
            created_from_multipart = True
            description = flask_request.form.get("description")
            care_conditions = {
                "light": flask_request.form.get("light"),
                "watering": flask_request.form.get("watering"),
                "soil": flask_request.form.get("soil")
            }

            for k in ("light", "watering", "soil"):
                v = flask_request.form.get(k)
                if v is not None:
                     care_conditions[k] = v
            care_conditions = {k: v for k, v in care_conditions.items() if v is not None}

        else:
            try:
                json_body = CreateRequestJsonBody.model_validate(
                    flask_request.get_json(silent=True) or {}
                )
            except ValidationError as e:
                return {"error": format_validation_error(e)}, 400

            description = json_body.description
            care_conditions = _parse_care_conditions(json_body.care_conditions)
            photos_payload = json_body.photos or []

        if not description:
            return {"error": "description is required", "received_form": list(flask_request.form.keys())}, 400

        req_model = DiagnosticRequest(
            client_id=user_id,
            status="new",
            description=description,
            care_conditions=care_conditions,
            payment_status="unpaid",
            created_at=utc_now(),
            updated_at=utc_now(),
        )
        db.session.add(req_model)
        db.session.commit()

        photos: List[RequestPhoto] = []

        if created_from_multipart:
            files = flask_request.files.getlist("photos")
            if not files:
                single = flask_request.files.get("photo")
                files = [single] if single else []

            if not files:
                return {"error": "At least one photo is required"}, 400

            for idx, f in enumerate(files):
                if not f:
                    continue
                photo_obj = _save_multipart_photo(f, request_id=req_model.id, index=idx, user_id=_get_user_id())
                db.session.add(photo_obj)
                photos.append(photo_obj)

            db.session.commit()
        else:
            if not photos_payload:
                return {"error": "photos are required in JSON mode"}, 400

            for idx, item in enumerate(photos_payload):
                if not isinstance(item, dict) or not item.get("s3_url"):
                    return {"error": "Each photo must be an object with `s3_url`"}, 400
                s3_url = item["s3_url"]
                if not (
                    str(s3_url).startswith("/uploads/")
                    or str(s3_url).startswith("s3://")
                    or str(s3_url).startswith("http://")
                    or str(s3_url).startswith("https://")
                ):
                    return {"error": "Unsupported `s3_url` format"}, 400
                is_main = bool(item.get("is_main", idx == 0))
                thumbnail_url = item.get("thumbnail_url")

                photo_obj = RequestPhoto(
                    request_id=req_model.id,
                    s3_url=s3_url,
                    thumbnail_url=thumbnail_url,
                    is_main=is_main,
                    uploaded_at=utc_now(),
                    ml_status=(
                        PhotoMlStatus.PENDING
                        if not thumbnail_url
                        else PhotoMlStatus.PROCESSING
                    ),
                )
                db.session.add(photo_obj)
                photos.append(photo_obj)

            db.session.commit()

        for p in photos:
            if p.thumbnail_url:
                continue
            process_request_photo.delay(p.id)

        for p in photos:
            try:
                db.session.refresh(p)
            except Exception:
                pass

        return req_model.to_dict(include_photos=True), 201

    @jwt_required()
    def get(self):
        user_id = _get_user_id()

        try:
            page = int(flask_request.args.get("page", 1))
            per_page = int(flask_request.args.get("per_page", 10))
        except ValueError:
            return {"error": "Invalid pagination parameters"}, 400

        page = max(page, 1)
        per_page = min(max(per_page, 1), 100)
        offset = (page - 1) * per_page

        total = DiagnosticRequest.query.filter_by(client_id=user_id).count()
        rows = (
            DiagnosticRequest.query.filter_by(client_id=user_id)
            .order_by(DiagnosticRequest.created_at.desc())
            .offset(offset)
            .limit(per_page)
            .all()
        )

        return {
            "items": [r.to_dict(include_photos=False) for r in rows],
            "page": page,
            "per_page": per_page,
            "total": total,
        }, 200

