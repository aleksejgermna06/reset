from __future__ import annotations

import uuid
from datetime import datetime
from typing import Dict, Optional, Tuple

from flask import current_app


class VideoConsultationRoom:
    _rooms: Dict[str, dict] = {}

    @classmethod
    def create_room(
        cls,
        request_id: int,
        client_id: int,
        expert_id: Optional[int] = None,
    ) -> str:
        room_id = f"cons_{request_id}_{uuid.uuid4().hex[:8]}"
        cls._rooms[room_id] = {
            "id": room_id,
            "request_id": request_id,
            "client_id": client_id,
            "expert_id": expert_id,
            "status": "waiting",
            "created_at": datetime.utcnow(),
            "ended_at": None,
            "participants": {},
            "drawing_history": [],
        }
        current_app.logger.info(
            "Video room created: %s for request %s", room_id, request_id
        )
        return room_id

    @classmethod
    def get_room(cls, room_id: str) -> Optional[dict]:
        return cls._rooms.get(room_id)

    @classmethod
    def user_can_access(cls, room: dict, user_id: int) -> bool:
        if user_id == room["client_id"]:
            return True
        if room.get("expert_id") == user_id:
            return True

        try:
            from app.expert_moderation.enums.enums import ResponseStatus
            from app.models.expert_response import ExpertResponse

            accepted = ExpertResponse.query.filter_by(
                request_id=room["request_id"],
                expert_id=user_id,
                status=ResponseStatus.ACCEPTED.value,
            ).first()
            return accepted is not None
        except Exception:
            return False

    @classmethod
    def resolve_role(cls, room: dict, user_id: int, is_expert_hint: bool) -> Optional[str]:
        if user_id == room["client_id"]:
            return "client"
        if room.get("expert_id") == user_id:
            return "expert"
        if is_expert_hint and room.get("expert_id") is None:
            room["expert_id"] = user_id
            return "expert"
        return None

    @classmethod
    def join_room(
        cls,
        room_id: str,
        user_id: int,
        is_expert: bool = False,
        socket_id: Optional[str] = None,
    ) -> bool:
        room = cls._rooms.get(room_id)
        if not room or room["status"] == "ended":
            return False

        role = cls.resolve_role(room, user_id, is_expert)
        if not role:
            return False

        room["participants"][user_id] = {
            "role": role,
            "joined_at": datetime.utcnow(),
            "socket_id": socket_id,
        }

        if len(room["participants"]) >= 2:
            room["status"] = "active"

        return True

    @classmethod
    def leave_room(cls, room_id: str, user_id: int) -> bool:
        room = cls._rooms.get(room_id)
        if not room:
            return False

        room["participants"].pop(user_id, None)
        if not room["participants"] and room["status"] == "ended":
            cls._rooms.pop(room_id, None)
        return True

    @classmethod
    def save_drawing_action(cls, room_id: str, user_id: int, action: dict) -> None:
        room = cls._rooms.get(room_id)
        if not room:
            return
        entry = {
            "user_id": user_id,
            "action": action,
            "timestamp": datetime.utcnow().isoformat(),
        }
        room["drawing_history"].append(entry)
        if len(room["drawing_history"]) > 500:
            room["drawing_history"] = room["drawing_history"][-500:]

    @classmethod
    def clear_drawing(cls, room_id: str) -> None:
        room = cls._rooms.get(room_id)
        if room:
            room["drawing_history"] = []

    @classmethod
    def end_consultation(cls, room_id: str) -> bool:
        room = cls._rooms.get(room_id)
        if not room:
            return False
        room["status"] = "ended"
        room["ended_at"] = datetime.utcnow()
        return True

    @classmethod
    def get_active_room_for_request(cls, request_id: int) -> Optional[dict]:
        for room in cls._rooms.values():
            if room["request_id"] == request_id and room["status"] != "ended":
                return room
        return None

    @classmethod
    def other_participant_ids(cls, room_id: str, exclude_user_id: int) -> list[int]:
        room = cls._rooms.get(room_id)
        if not room:
            return []
        return [
            uid for uid in room["participants"]
            if uid != exclude_user_id
        ]

    @classmethod
    def get_all_rooms(cls) -> Dict[str, dict]:
        return cls._rooms.copy()