"""
Видео-консультации: WebRTC в браузере + AR-разметка для эксперта.

Подключается из create_app через register_video_module().
"""

from app.video.endpoints import video_bp, video_ns
from app.video.room_manager import VideoConsultationRoom
from app.video.video_sockets import attach_video_sockets
from app.video.webrtc_config import get_ice_servers

_installed = False


def register_video_module(app, api, socketio) -> None:
    """REST API, страница консультации и Socket.IO signaling."""
    global _installed
    if _installed:
        return

    if not getattr(api, "_video_ns_added", False):
        api.add_namespace(video_ns, path="/video")
        api._video_ns_added = True
    if "video_consultation" not in app.blueprints:
        app.register_blueprint(video_bp)
    attach_video_sockets(socketio)
    _installed = True


__all__ = [
    "video_bp",
    "video_ns",
    "VideoConsultationRoom",
    "get_ice_servers",
    "register_video_module",
    "attach_video_sockets",
]
