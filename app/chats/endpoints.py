from flask_restx import Namespace, Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask import request

from app import db
from app.chats.service import ChatService
from app.chats.dto import (
    message_request, message_response,
    chat_room_response, rooms_response, messages_response
)
from app.chats.dto import chat_ns


chat_service = ChatService()


@chat_ns.route('/rooms')
class ChatRooms(Resource):
    @jwt_required()
    @chat_ns.marshal_with(rooms_response)
    def get(self):
        """Список чатов пользователя"""
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)

        return chat_service.get_user_rooms(user_id, page, per_page)


@chat_ns.route('/rooms/request/<int:request_id>')
class ChatRoomByRequest(Resource):
    @jwt_required()
    def get(self, request_id):
        """Получить комнату по ID заявки"""
        user_id = get_jwt_identity()
        return chat_service.get_room_by_request(request_id, user_id)

    @jwt_required()
    def post(self, request_id):
        """Создать или получить комнату по ID заявки"""
        user_id = get_jwt_identity()
        return chat_service.create_or_get_room(request_id, user_id)


@chat_ns.route('/rooms/<int:room_id>/messages')
class RoomMessages(Resource):
    @jwt_required()
    @chat_ns.marshal_with(messages_response)
    def get(self, room_id):
        """История сообщений комнаты"""
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)

        return chat_service.get_room_messages(room_id, user_id, page, per_page)

    @jwt_required()
    @chat_ns.marshal_with(message_response, code=201)
    def post(self, room_id):
        """Отправить сообщение"""
        user_id = get_jwt_identity()
        data = request.get_json()

        from datetime import datetime
        from flask_restx import abort
        from app.models.user import User
        sender = User.query.get(user_id)
        if sender and sender.is_muted and (
            sender.muted_until is None or datetime.utcnow() < sender.muted_until
        ):
            abort(403, "Вы временно ограничены и не можете отправлять сообщения")

        return chat_service.send_message_rest(
            room_id=room_id,
            sender_id=user_id,
            content=data.get('content'),
            message_type=data.get('message_type', 'text')
        )


@chat_ns.route('/messages/<int:message_id>')
class MessageDetail(Resource):
    @jwt_required()
    @chat_ns.marshal_with(message_response)
    def put(self, message_id):
        """Редактировать сообщение"""
        user_id = get_jwt_identity()
        data = request.get_json()

        return chat_service.edit_message(
            message_id=message_id,
            user_id=user_id,
            new_content=data.get('content')
        )

    @jwt_required()
    def delete(self, message_id):
        """Удалить сообщение"""
        user_id = get_jwt_identity()

        return chat_service.delete_message(message_id, user_id), 200


@chat_ns.route('/rooms/request/<int:request_id>/messages')
class ChatMessagesByRequest(Resource):
    @jwt_required()
    def get(self, request_id):
        """Получить сообщения чата по ID заявки"""
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)

        return chat_service.get_messages_by_request(request_id, user_id, page, per_page)


@chat_ns.route('/unread/count')
class UnreadCount(Resource):
    @jwt_required()
    def get(self):
        """Количество непрочитанных сообщений"""
        user_id = get_jwt_identity()
        return chat_service.get_unread_count(user_id)


@chat_ns.route('/messages/<int:message_id>/reactions')
class MessageReactions(Resource):
    @jwt_required()
    def post(self, message_id):
        """Добавить/удалить реакцию"""
        user_id = get_jwt_identity()
        data = request.get_json()
        emoji = data.get('emoji')

        return chat_service.toggle_reaction(message_id, user_id, emoji), 200