from datetime import datetime

from flask import Blueprint, render_template, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields

from app.expert_moderation.enums.enums import ResponseStatus
from app.models.expert_response import ExpertResponse
from app.models.request import Request
from app.video.room_manager import VideoConsultationRoom
from app.video.service import VideoConsultationService
from app.video.webrtc_config import get_ice_servers


def _accepted_expert_id_for_request(request_id: int) -> int | None:
    """ID эксперта с принятым откликом по заявке."""
    accepted = ExpertResponse.query.filter_by(
        request_id=request_id,
        status=ResponseStatus.ACCEPTED.value,
    ).first()
    return accepted.expert_id if accepted else None

video_bp = Blueprint(
    "video_consultation",
    __name__,
    url_prefix="/video",
    template_folder="templates",
    static_folder="static",
)

video_ns = Namespace("video", description="Видео-консультации")

start_consultation_model = video_ns.model(
    "StartConsultation",
    {"request_id": fields.Integer(required=True, description="ID заявки")},
)


def _resolve_request_access(request_id: int, user_id: int):
    request_obj = Request.query.get(request_id)
    if not request_obj:
        return None, None, None

    is_client = request_obj.client_id == user_id
    is_expert = False
    expert_id = None

    if not is_client:
        accepted = ExpertResponse.query.filter_by(
            request_id=request_id,
            expert_id=user_id,
            status=ResponseStatus.ACCEPTED.value,
        ).first()
        is_expert = bool(accepted)
        if is_expert:
            expert_id = user_id

    if not is_client and not is_expert:
        return request_obj, False, None

    return request_obj, is_client, expert_id


# @video_ns.route("/start")
# class StartVideoConsultation(Resource):
#     @jwt_required()
#     @video_ns.expect(start_consultation_model)
#     def post(self):
#         """Создать или получить комнату видео-консультации по заявке."""
#         user_id = int(get_jwt_identity())
#         data = video_ns.payload or {}
#         request_id = data.get("request_id")
#
#         request_obj, is_client, expert_id = _resolve_request_access(request_id, user_id)
#         if request_obj is False:
#             return {"error": "Access denied"}, 403
#         if not request_obj:
#             return {"error": "Request not found"}, 404
#
#         existing = VideoConsultationRoom.get_active_room_for_request(request_id)
#         if existing:
#             return {
#                 "room_id": existing["id"],
#                 "status": existing["status"],
#                 "join_url": f"/video/consultation/{existing['id']}",
#                 "already_exists": True,
#             }, 200
#
#         room_expert_id = expert_id or _accepted_expert_id_for_request(request_id)
#
#         room_id = VideoConsultationRoom.create_room(
#             request_id=request_id,
#             client_id=request_obj.client_id,
#             expert_id=room_expert_id,
#         )
#
#         return {
#             "room_id": room_id,
#             "status": "waiting",
#             "join_url": f"/video/consultation/{room_id}",
#             "created_at": datetime.utcnow().isoformat(),
#         }, 201

@video_ns.route("/start")
class StartVideoConsultation(Resource):
    @jwt_required()
    @video_ns.expect(start_consultation_model)
    def post(self):
        user_id = int(get_jwt_identity())
        request_id = (video_ns.payload or {}).get("request_id")

        return VideoConsultationService().start_consultation(user_id, request_id)


@video_ns.route("/config")
class WebRTCConfig(Resource):
    @jwt_required()
    def get(self):
        return {"iceServers": get_ice_servers()}, 200


@video_ns.route("/room/<string:room_id>")
class VideoRoom(Resource):
    @jwt_required()
    def get(self, room_id):
        user_id = int(get_jwt_identity())
        room = VideoConsultationRoom.get_room(room_id)
        if not room:
            return {"error": "Room not found"}, 404
        if not VideoConsultationRoom.user_can_access(room, user_id):
            return {"error": "Access denied"}, 403

        return {
            "room_id": room["id"],
            "request_id": room["request_id"],
            "status": room["status"],
            "created_at": room["created_at"].isoformat() if room["created_at"] else None,
            "participants": list(room["participants"].keys()),
            "is_expert": user_id == room.get("expert_id"),
            "join_url": f"/video/consultation/{room_id}",
        }, 200

    @jwt_required()
    def delete(self, room_id):
        user_id = int(get_jwt_identity())
        room = VideoConsultationRoom.get_room(room_id)
        if not room:
            return {"error": "Room not found"}, 404
        if not VideoConsultationRoom.user_can_access(room, user_id):
            return {"error": "Access denied"}, 403

        VideoConsultationRoom.end_consultation(room_id)
        return {"message": "Consultation ended successfully"}, 200


@video_ns.route('/verify-expert-password')
class VerifyExpertPassword(Resource):
    def post(self):
        import os
        data = request.get_json()
        #password = data.get('password', '')
        expert_password = os.environ.get('EXPERT_PASSWORD', '1111')

        #if password == expert_password:
        if '1111' == expert_password:
            return {'valid': True}, 200
        return {'valid': False}, 401


@video_bp.route("/consultation/<string:room_id>")
def consultation_page(room_id):
    is_expert = False
    return render_template(
        "consultation.html",
        room_id=room_id,
        is_expert=is_expert,
        request_id=request.args.get("request_id", ""),
    )
