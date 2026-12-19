from app import db
from app.models.chat_rooms import ChatRoom
from app.models.messages import Message
from app.core.error_handlers.service_error import ServiceError
from app.core.error_handlers.error_code import ErrorCode
from datetime import datetime
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class ChatService:

    def get_user_rooms(self, user_id: int, page: int = 1, per_page: int = 20) -> Dict:
        """Список чатов пользователя"""
        query = ChatRoom.query.filter(
            (ChatRoom.client_id == user_id) | (ChatRoom.expert_id == user_id),
            ChatRoom.status == 'active'
        ).order_by(ChatRoom.last_message_at.desc())

        paginated = query.paginate(page=page, per_page=per_page)

        return {
            'rooms': [room.to_dict(user_id) for room in paginated.items],
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages
        }

    def get_room_by_request(self, request_id: int, user_id: int) -> Dict:
        """Получить комнату по ID заявки"""
        room = ChatRoom.query.filter_by(request_id=request_id).first()

        if not room:
            return {'room': None, 'request_id': request_id}

        user_id_int = int(user_id) if isinstance(user_id, str) else user_id

        if room.client_id != user_id_int and room.expert_id != user_id_int:
            raise ServiceError(code=ErrorCode.FORBIDDEN, message="Access denied")

        return {
            'room': room.to_dict(user_id_int),
            'request_id': request_id
        }

    def create_or_get_room(self, request_id: int, user_id: int) -> Dict:
        """Создать или получить комнату"""
        from app.models.request import Request
        from app.models.expert_response import ExpertResponse
        from app import db

        request_obj = Request.query.get(request_id)
        if not request_obj:
            raise ServiceError(code=ErrorCode.NOT_FOUND, message="Request not found")

        accepted_response = ExpertResponse.query.filter_by(
            request_id=request_id,
            status='accepted'
        ).first()

        if not accepted_response:
            accepted_response = ExpertResponse.query.filter_by(
                request_id=request_id
            ).first()

        if not accepted_response:
            raise ServiceError(code=ErrorCode.VALIDATION_ERROR, message="No expert found for this request")

        room = ChatRoom.query.filter_by(request_id=request_id).first()

        if not room:
            room = ChatRoom(
                request_id=request_id,
                client_id=request_obj.client_id,
                expert_id=accepted_response.expert_id,
                status='active'
            )
            db.session.add(room)
            db.session.commit()
            logger.info(
                f"Created new room {room.id} for request {request_id} (client={room.client_id}, expert={room.expert_id})")

        return {
            'id': room.id,
            'request_id': room.request_id,
            'client_id': room.client_id,
            'expert_id': room.expert_id,
            'status': 'active'
        }

    def get_room_messages(self, room_id: int, user_id: int, page: int = 1, per_page: int = 50) -> Dict:
        """Получить сообщения комнаты"""
        room = self._check_access(room_id, user_id)
        if not room:
            raise ServiceError(code=ErrorCode.FORBIDDEN, message="Access denied")

        self._reset_unread(room, user_id)

        Message.query.filter(
            Message.room_id == room_id,
            Message.sender_id != user_id,
            Message.is_read == False
        ).update({'is_read': True, 'read_at': datetime.utcnow()})
        db.session.commit()

        query = Message.query.filter(
            Message.room_id == room_id,
            Message.is_deleted == False
        ).order_by(Message.created_at.desc())

        paginated = query.paginate(page=page, per_page=per_page)

        return {
            'messages': [msg.to_dict() for msg in reversed(paginated.items)],
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages,
            'room_id': room_id
        }

    def get_messages_by_request(self, request_id: int, user_id: int, page: int = 1, per_page: int = 50) -> Dict:
        """Получить сообщения по ID заявки"""
        room = ChatRoom.query.filter_by(request_id=request_id).first()

        if not room:
            return {
                'messages': [],
                'room_exists': False,
                'request_id': request_id
            }

        return self.get_room_messages(room.id, user_id, page, per_page)

    def send_message_rest(self, room_id: int, sender_id: int, content: str, message_type: str = 'text') -> Dict:
        """Отправить сообщение через REST"""
        room = self._check_access(room_id, sender_id)
        if not room:
            raise ServiceError(code=ErrorCode.FORBIDDEN, message="Access denied")

        if not content or not content.strip():
            raise ServiceError(code=ErrorCode.VALIDATION_ERROR, message="Message cannot be empty")

        message = Message(
            room_id=room_id,
            sender_id=sender_id,
            message_type=message_type,
            content=content
        )
        db.session.add(message)

        room.last_message = content[:200]
        room.last_message_at = datetime.utcnow()
        room.last_message_sender_id = sender_id

        if sender_id == room.client_id:
            room.expert_unread += 1
        else:
            room.client_unread += 1

        db.session.commit()

        return message.to_dict()

    def edit_message(self, message_id: int, user_id: int, new_content: str) -> Dict:
        """Редактировать сообщение"""
        message = Message.query.get(message_id)

        if not message:
            raise ServiceError(code=ErrorCode.NOT_FOUND, message="Message not found")

        message.content = new_content
        message.is_edited = True
        message.edited_at = datetime.utcnow()
        db.session.commit()

        return message.to_dict()

    def delete_message(self, message_id: int, user_id: int) -> Dict:
        """Удалить сообщение"""
        message = Message.query.get(message_id)

        if not message:
            raise ServiceError(code=ErrorCode.NOT_FOUND, message="Message not found")

        message.is_deleted = True
        db.session.commit()

        return {'message': 'Message deleted successfully'}

    def get_unread_count(self, user_id: int) -> Dict:
        """Получить количество непрочитанных сообщений"""
        result = db.session.query(
            db.func.coalesce(db.func.sum(ChatRoom.client_unread), 0)
        ).filter(ChatRoom.client_id == user_id).scalar()

        total = result or 0

        expert_result = db.session.query(
            db.func.coalesce(db.func.sum(ChatRoom.expert_unread), 0)
        ).filter(ChatRoom.expert_id == user_id).scalar()

        total += expert_result or 0

        return {'unread_count': total}

    def _check_access(self, room_id: int, user_id: int) -> Optional[ChatRoom]:
        """Проверить доступ пользователя к комнате"""
        room = ChatRoom.query.get(room_id)

        if not room:
            return None

        user_id_int = int(user_id) if isinstance(user_id, str) else user_id

        if room.client_id == user_id_int or room.expert_id == user_id_int:
            return room

        return None

    def _reset_unread(self, room: ChatRoom, user_id: int):
        """Сбросить счётчик непрочитанных"""
        if user_id == room.client_id:
            room.client_unread = 0
        else:
            room.expert_unread = 0
        db.session.commit()

    def toggle_reaction(self, message_id: int, user_id: int, emoji: str) -> Dict:
        """Добавить или удалить реакцию на сообщение (только одна реакция на пользователя)"""
        from app.run import socketio

        if not emoji:
            raise ServiceError(code=ErrorCode.VALIDATION_ERROR, message="Emoji required")

        message = Message.query.get(message_id)
        if not message:
            raise ServiceError(code=ErrorCode.NOT_FOUND, message="Message not found")

        reactions = message.reactions or {}

        normalized_reactions = {}
        for em, users in reactions.items():
            normalized_users = []
            for uid in users:
                try:
                    normalized_users.append(int(uid))
                except (ValueError, TypeError):
                    pass
            if normalized_users:
                normalized_reactions[em] = normalized_users
        reactions = normalized_reactions

        user_id_int = int(user_id) if isinstance(user_id, str) else user_id

        current_reaction_exists = emoji in reactions and user_id_int in reactions.get(emoji, [])

        if current_reaction_exists:
            reactions[emoji].remove(user_id_int)
            if not reactions[emoji]:
                del reactions[emoji]
        else:
            for em in list(reactions.keys()):
                if user_id_int in reactions[em]:
                    reactions[em].remove(user_id_int)
                    if not reactions[em]:
                        del reactions[em]

            if emoji in reactions:
                reactions[emoji].append(user_id_int)
            else:
                reactions[emoji] = [user_id_int]

        message.reactions = reactions
        db.session.commit()

        socketio.emit('message_reaction', {
            'message_id': message_id,
            'reactions': reactions
        }, room=f'chat_{message.room_id}')

        return {'reactions': reactions}

