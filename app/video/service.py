from __future__ import annotations

from typing import Optional, Tuple
from datetime import datetime
from flask import current_app
from app.video.room_manager import VideoConsultationRoom


class VideoConsultationError(Exception):
    pass


class AccessDeniedError(VideoConsultationError):
    pass


class RequestNotFoundError(VideoConsultationError):
    pass


class VideoConsultationService:

    def __init__(self):
        self.room_manager = VideoConsultationRoom

    def start_consultation(self, user_id: int, request_id: int) -> Tuple[dict, int]:

        existing_room = self.room_manager.get_active_room_for_request(request_id)
        if existing_room:
            return {
                "room_id": existing_room["id"],
                "status": existing_room["status"],
                "join_url": f"/video/consultation/{existing_room['id']}",
                "already_exists": True,
            }, 200

        from app.models.request import Request
        from app.models.expert_response import ExpertResponse
        from app.expert_moderation.enums.enums import ResponseStatus

        request_obj = Request.query.get(request_id)
        if not request_obj:
            raise RequestNotFoundError(f"Request {request_id} not found")

        is_client = request_obj.client_id == user_id
        is_expert = ExpertResponse.query.filter_by(
            request_id=request_id,
            expert_id=user_id,
            status=ResponseStatus.ACCEPTED.value
        ).first() is not None

        if not is_client and not is_expert:
            raise AccessDeniedError(f"User {user_id} has no access to request {request_id}")

        expert_id = None
        if is_expert:
            expert_response = ExpertResponse.query.filter_by(
                request_id=request_id,
                expert_id=user_id,
                status=ResponseStatus.ACCEPTED.value
            ).first()
            expert_id = expert_response.expert_id if expert_response else None

        room_id = self.room_manager.create_room(
            request_id=request_id,
            client_id=request_obj.client_id,
            expert_id=expert_id,
        )

        current_app.logger.info(
            "Created new room %s for request %s by user %s",
            room_id, request_id, user_id
        )

        return {
            "room_id": room_id,
            "status": "waiting",
            "join_url": f"/video/consultation/{room_id}",
            "created_at": datetime.utcnow().isoformat(),
            "already_exists": False,
        }, 201