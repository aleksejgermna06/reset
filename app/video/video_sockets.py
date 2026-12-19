import logging

from flask import request as flask_request
from flask import request
from flask_jwt_extended import decode_token
from flask_socketio import emit, join_room, leave_room

from app.video.room_manager import VideoConsultationRoom

logger = logging.getLogger(__name__)

_sid_to_user: dict[str, int] = {}


def get_user_id_from_socket() -> int | None:
    token = flask_request.args.get("token")
    if not token:
        return None
    try:
        decoded = decode_token(token)
        user_id = decoded.get("sub")
        return int(user_id) if user_id else None
    except Exception as exc:
        logger.error("Token decode error: %s", exc)
        return None


def _emit_to_others(event: str, payload: dict, room_id: str, from_user_id: int):
    emit(
        event,
        payload,
        room=room_id,
        include_self=False,
        skip_sid=request.sid,
    )


def attach_video_sockets(socketio):

    @socketio.on("video:join")
    def handle_video_join(data):
        user_id = get_user_id_from_socket()
        logger.info(f"User ID: {user_id}")
        if not user_id:
            emit("video:error", {"message": "Unauthorized"})
            return

        room_id = (data or {}).get("room_id")
        is_expert = bool((data or {}).get("is_expert", False))

        if not room_id:
            emit("video:error", {"message": "Room ID is required"})
            return

        room = VideoConsultationRoom.get_room(room_id)
        if not room:
            emit("video:error", {"message": "Room not found"})
            return

        if not VideoConsultationRoom.user_can_access(room, user_id):
            if not VideoConsultationRoom.resolve_role(room, user_id, is_expert):
                emit("video:error", {"message": "Access denied"})
                return

        sid = request.sid
        _sid_to_user[sid] = user_id

        if not VideoConsultationRoom.join_room(
                room_id, user_id, is_expert=is_expert, socket_id=sid
        ):
            emit("video:error", {"message": "Failed to join room"})
            return

        join_room(room_id)
        room = VideoConsultationRoom.get_room(room_id)
        role = room["participants"][user_id]["role"]

        emit("video:joined", {
            "room_id": room_id,
            "user_id": user_id,
            "role": role,
            "status": room["status"],
        })

        emit(
            "video:user_joined",
            {"user_id": user_id, "role": role},
            room=room_id,
            include_self=False,
        )

        if room.get("drawing_history"):
            emit("video:drawing_history", {"history": room["drawing_history"]})

        logger.info("User %s joined video room %s as %s", user_id, room_id, role)

    @socketio.on("video:leave")
    def handle_video_leave(data):
        user_id = get_user_id_from_socket()
        if not user_id:
            return

        room_id = (data or {}).get("room_id")
        if not room_id:
            return

        sid = request.sid

        VideoConsultationRoom.leave_room(room_id, user_id)
        leave_room(room_id)
        _sid_to_user.pop(sid, None)

        emit("video:user_left", {"user_id": user_id}, room=room_id, include_self=False)
        logger.info("User %s left video room %s", user_id, room_id)

    @socketio.on("video:offer")
    def handle_offer(data):
        user_id = get_user_id_from_socket()
        if not user_id:
            return

        room_id = (data or {}).get("room_id")
        offer = (data or {}).get("offer")
        target_user = (data or {}).get("target_user")

        payload = {"offer": offer, "from_user": user_id}

        if target_user:
            emit("video:offer", payload, room=f"user_{target_user}")
        else:
            _emit_to_others("video:offer", payload, room_id, user_id)

    @socketio.on("video:answer")
    def handle_answer(data):
        user_id = get_user_id_from_socket()
        if not user_id:
            return

        room_id = (data or {}).get("room_id")
        answer = (data or {}).get("answer")
        target_user = (data or {}).get("target_user")

        payload = {"answer": answer, "from_user": user_id}

        if target_user:
            emit("video:answer", payload, room=f"user_{target_user}")
        else:
            _emit_to_others("video:answer", payload, room_id, user_id)

    @socketio.on("video:ice-candidate")
    def handle_ice_candidate(data):
        user_id = get_user_id_from_socket()
        if not user_id:
            return

        room_id = (data or {}).get("room_id")
        candidate = (data or {}).get("candidate")
        target_user = (data or {}).get("target_user")

        payload = {"candidate": candidate, "from_user": user_id}

        if target_user:
            emit("video:ice-candidate", payload, room=f"user_{target_user}")
        else:
            _emit_to_others("video:ice-candidate", payload, room_id, user_id)

    @socketio.on("drawing:action")
    def handle_drawing_action(data):
        user_id = get_user_id_from_socket()
        if not user_id:
            return

        room_id = (data or {}).get("room_id")
        action = (data or {}).get("action")

        if not room_id or not action:
            return

        room = VideoConsultationRoom.get_room(room_id)
        if not room:
            return

        role = room["participants"].get(user_id, {}).get("role")

        if role != "expert" and action.get("type") not in ("clear",):
            emit("video:error", {"message": "Only expert can annotate"})
            return

        if action.get("type") == "clear":
            VideoConsultationRoom.clear_drawing(room_id)

        VideoConsultationRoom.save_drawing_action(room_id, user_id, action)

        emit(
            "drawing:action",
            {"user_id": user_id, "action": action},
            room=room_id,
            include_self=False,
        )

    @socketio.on("video:end")
    def handle_end_consultation(data):
        user_id = get_user_id_from_socket()
        if not user_id:
            return

        room_id = (data or {}).get("room_id")
        if not room_id:
            return

        room = VideoConsultationRoom.get_room(room_id)
        if not room or not VideoConsultationRoom.user_can_access(room, user_id):
            return

        VideoConsultationRoom.end_consultation(room_id)
        emit("video:ended", {"message": "Consultation ended"}, room=room_id)
        logger.info("Video consultation %s ended by user %s", room_id, user_id)

    @socketio.on("disconnect")
    def handle_disconnect():
        sid = request.sid
        user_id = _sid_to_user.pop(sid, None)

        if user_id:
            for room_id, room in VideoConsultationRoom.get_all_rooms().items():
                if user_id in room.get("participants", {}):
                    VideoConsultationRoom.leave_room(room_id, user_id)
                    leave_room(room_id)
                    emit("video:user_left", {"user_id": user_id}, room=room_id, include_self=False)
                    logger.info("User %s disconnected from room %s", user_id, room_id)