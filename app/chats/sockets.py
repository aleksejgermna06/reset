from app.chats.rate_limit import check_rate_limit
from app.run import socketio
from flask import request
from flask_socketio import join_room
from flask_jwt_extended import decode_token
from app.chats.service import ChatService
from app.models.messages import Message
from app import db
import logging
from app.models.chat_rooms import ChatRoom
from app.telegram.service import TelegramService
from app.telegram.moderation_service import ModerationService
from datetime import datetime

logger = logging.getLogger(__name__)

chat_service = ChatService()
connected_users = {}


def get_user_id_from_socket():
    token = request.args.get('token')
    if not token:
        logger.error(f"No token in query for {request.sid if hasattr(request, 'sid') else 'unknown'}")
        return None
    try:
        decoded = decode_token(token)

        user_id = decoded.get('sub')
        if user_id:
            user_id = int(user_id) if isinstance(user_id, str) else user_id
        return user_id
    except Exception as e:
        logger.error(f"Token decode error: {e}")
        return None


def register_chat_sockets():
    @socketio.on('connect')
    def handle_connect():
        try:
            user_id = get_user_id_from_socket()
            sid = request.sid if hasattr(request, 'sid') else str(request)
            if user_id:
                try:
                    connected_users[sid] = user_id
                    join_room(f'user_{user_id}')
                    logger.info("User %s connected, joined room user_%s", user_id, user_id)
                    return True
                except Exception as e:
                    logger.error("Socket connect error for user %s: %s", user_id, e, exc_info=True)
                    return False
            logger.warning("Socket connect failed: no user for sid %s", sid)
            return False
        except Exception as e:
            logger.error(f"CRITICAL: Unhandled exception in handle_connect: {e}", exc_info=True)
            return False

    @socketio.on('disconnect')
    def handle_disconnect():
        sid = request.sid if hasattr(request, 'sid') else str(request)
        if sid in connected_users:
            user_id = connected_users[sid]
            socketio.server.leave_room(sid, f'user_{user_id}')
            del connected_users[sid]
            logger.info(f"User {user_id} disconnected")

    @socketio.on('chat:join')
    def handle_join(data):
        sid = request.sid if hasattr(request, 'sid') else str(request)
        user_id = connected_users.get(sid)
        if not user_id:
            return

        room_id = data.get('room_id')
        if not room_id:
            return

        if not chat_service._check_access(room_id, user_id):
            socketio.emit('chat:error', {'message': 'Access denied'}, room=sid)
            return

        room_name = f'chat_{room_id}'
        socketio.server.enter_room(sid, room_name)
        messages_data = chat_service.get_room_messages(room_id, user_id, page=1, per_page=50)
        socketio.emit('chat:joined', {
            'room_id': room_id,
            'messages': messages_data['messages']
        }, room=sid)
        logger.info(f"User {user_id} joined room {room_name}")

    @socketio.on('chat:message')
    def handle_message(data):
        sid = request.sid if hasattr(request, 'sid') else str(request)
        user_id = connected_users.get(sid)
        if not user_id:
            socketio.emit('chat:error', {'message': 'Not authenticated'}, room=sid)
            return

        from app.models.user import User
        user = User.query.get(user_id)
        if user and user.is_blocked:
            socketio.emit('chat:error', {
                'message': f'🚫 Вы заблокированы. Причина: {user.block_reason or "Нарушение правил"}.'
            }, room=sid)
            return

        if user and user.is_muted and user.muted_until and datetime.utcnow() < user.muted_until:
            remaining_seconds = int((user.muted_until - datetime.utcnow()).total_seconds())
            remaining_seconds = max(remaining_seconds, 1)
            socketio.emit('chat:error', {
                'message': f'🔇 Вы временно ограничены. Подождите {remaining_seconds} секунд.'
            }, room=sid)
            return

        if check_rate_limit(user_id, 'message_send', window_seconds=30, max_attempts=6):
            socketio.emit('chat:error', {
                'message': 'Слишком много сообщений. Подождите 30 секунд.'
            }, room=sid)
            return

        content = data.get('content', '').strip()
        if not content:
            return

        room_id = data.get('room_id')
        request_id = data.get('request_id')

        if not room_id and request_id:
            try:
                room_data = chat_service.create_or_get_room(request_id, user_id)
                room_id = room_data.get('id')
                if room_id:
                    room_name = f'chat_{room_id}'
                    socketio.server.enter_room(sid, room_name)
                    logger.info(f"User {user_id} auto-joined room {room_name}")
            except Exception as e:
                logger.error(f"Error creating room: {e}")
                socketio.emit('chat:error', {'message': str(e)}, room=sid)
                return

        if not room_id:
            socketio.emit('chat:error', {'message': 'room_id or request_id required'}, room=sid)
            return

        if not chat_service._check_access(room_id, user_id):
            socketio.emit('chat:error', {'message': 'Access denied'}, room=sid)
            return

        moderation_result = ModerationService.check_message(
            text=content,
            user_id=user_id,
            chat_id=str(room_id or request_id or 0),
        )
        if not moderation_result.get('is_allowed', True):
            socketio.emit('chat:error', {'message': moderation_result.get('message') or 'Сообщение заблокировано'}, room=sid)
            return

        user = User.query.get(user_id)
        if user and user.is_blocked:
            socketio.emit('chat:error', {
                'message': f'🚫 Вы заблокированы. Причина: {user.block_reason or "Нарушение правил"}.'
            }, room=sid)
            return

        if user and user.is_muted and user.muted_until and datetime.utcnow() < user.muted_until:
            remaining_seconds = int((user.muted_until - datetime.utcnow()).total_seconds())
            remaining_seconds = max(remaining_seconds, 1)
            socketio.emit('chat:error', {
                'message': f'🔇 Вы временно ограничены. Подождите {remaining_seconds} секунд.'
            }, room=sid)
            return

        try:
            message = Message(
                room_id=room_id,
                sender_id=user_id,
                content=content,
                message_type='text'
            )
            db.session.add(message)
            db.session.commit()

            room = chat_service._check_access(room_id, user_id)
            recipient_id = None
            if room:
                room.last_message = content[:200]
                room.last_message_at = db.func.now()
                room.last_message_sender_id = user_id
                if user_id == room.client_id:
                    room.expert_unread += 1
                    recipient_id = room.expert_id
                else:
                    room.client_unread += 1
                    recipient_id = room.client_id
                db.session.commit()

            room_name = f'chat_{room_id}'
            socketio.emit('chat:message', {
                'message': message.to_dict(),
                'room_id': room_id
            }, room=room_name)

            if recipient_id:
                try:
                    from app.models.notification import Notification
                    from app.profiles.enums.notification_type_enum import NotificationType
                    from app.models.user import User

                    sender = User.query.get(user_id)
                    sender_name = sender.username if sender else 'Пользователь'

                    notification = Notification(
                        to_user_id=recipient_id,
                        from_user_id=user_id,
                        message=f"Новое сообщение от {sender_name}",
                        notification_type=NotificationType.IN_APP,
                        metadata={'room_id': room_id, 'request_id': room.request_id if room else None},
                        is_read=False
                    )
                    db.session.add(notification)
                    db.session.commit()

                    socketio.emit('new_notification', {
                        'id': notification.id,
                        'message': notification.message,
                        'type': 'chat_message',
                        'room_id': room_id,
                        'request_id': room.request_id if room else None,
                        'sender_name': sender_name
                    }, room=f'user_{recipient_id}')

                    telegram_title = "💬 Новое сообщение"
                    telegram_message = f"От: {sender_name}\nЗаявка #{room.request_id if room else '?'}\n\n{content[:200]}"

                    telegram_success = TelegramService.send_to_user(
                        user_id=recipient_id,
                        title=telegram_title,
                        message=telegram_message
                    )

                    if telegram_success:
                        logger.info(f"✅ Telegram notification sent to user {recipient_id}")
                    else:
                        logger.info(f"⚠️ Telegram not connected for user {recipient_id}")

                except Exception as e:
                    logger.error(f"Failed to send notification: {e}")

            logger.info(f"Message {message.id} saved, room {room_id}")

        except Exception as e:
            logger.error(f"Error saving message: {e}")
            db.session.rollback()
            socketio.emit('chat:error', {'message': 'Failed to save message'}, room=sid)

    @socketio.on('chat:typing')
    def handle_typing(data):
        sid = request.sid if hasattr(request, 'sid') else str(request)
        user_id = connected_users.get(sid)
        if not user_id:
            return

        room_id = data.get('room_id')
        request_id = data.get('request_id')
        is_typing = data.get('is_typing', False)

        if not room_id and request_id:
            room = ChatRoom.query.filter_by(request_id=request_id).first()
            if room:
                room_id = room.id

        if room_id:
            room_name = f'chat_{room_id}'
            socketio.emit('chat:typing', {
                'user_id': user_id,
                'is_typing': is_typing
            }, room=room_name, include_self=False)

    @socketio.on('chat:delete_message')
    def handle_delete_message(data):
        sid = request.sid if hasattr(request, 'sid') else str(request)
        user_id = connected_users.get(sid)
        if not user_id:
            return

        message_id = data.get('message_id')

        message = Message.query.get(message_id)

        message.is_deleted = True
        db.session.commit()

        socketio.emit('chat:message_deleted', {
            'message_id': message_id,
            'room_id': message.room_id
        }, room=f'chat_{message.room_id}')

        logger.info(f"Message {message_id} deleted by user {user_id}")


    @socketio.on('chat:get_unread')
    def handle_get_unread(data):
        """Получить количество непрочитанных сообщений для конкретного диалога"""
        sid = request.sid if hasattr(request, 'sid') else str(request)
        user_id = connected_users.get(sid)
        if not user_id:
            socketio.emit('chat:unread_count', {'error': 'Not authenticated'}, room=sid)
            return

        room_id = data.get('room_id')
        request_id = data.get('request_id')

        if not room_id and request_id:
            room = ChatRoom.query.filter_by(request_id=request_id).first()
            if room:
                room_id = room.id

        if not room_id:
            socketio.emit('chat:unread_count', {'error': 'room_id or request_id required'}, room=sid)
            return

        room = chat_service._check_access(room_id, user_id)
        if not room:
            socketio.emit('chat:unread_count', {'error': 'Access denied'}, room=sid)
            return

        unread_count = 0
        if user_id == room.client_id:
            unread_count = room.client_unread
        else:
            unread_count = room.expert_unread

        socketio.emit('chat:unread_count', {
            'room_id': room_id,
            'unread_count': unread_count,
            'request_id': room.request_id
        }, room=sid)

        logger.info(f"Unread count for user {user_id} in room {room_id}: {unread_count}")

    @socketio.on('chat:mark_read')
    def handle_mark_read(data):
        """Отметить все сообщения в диалоге как прочитанные"""
        sid = request.sid if hasattr(request, 'sid') else str(request)
        user_id = connected_users.get(sid)
        if not user_id:
            socketio.emit('chat:error', {'message': 'Not authenticated'}, room=sid)
            return

        room_id = data.get('room_id')
        request_id = data.get('request_id')

        if not room_id and request_id:
            room = ChatRoom.query.filter_by(request_id=request_id).first()
            if room:
                room_id = room.id

        if not room_id:
            socketio.emit('chat:error', {'message': 'room_id or request_id required'}, room=sid)
            return

        room = chat_service._check_access(room_id, user_id)
        if not room:
            socketio.emit('chat:error', {'message': 'Access denied'}, room=sid)
            return

        Message.query.filter(
            Message.room_id == room_id,
            Message.sender_id != user_id,
            Message.is_read == False
        ).update({'is_read': True, 'read_at': db.func.now()})

        if user_id == room.client_id:
            room.client_unread = 0
        else:
            room.expert_unread = 0

        db.session.commit()

        recipient_id = room.expert_id if user_id == room.client_id else room.client_id
        socketio.emit('chat:messages_read', {
            'room_id': room_id,
            'user_id': user_id
        }, room=f'user_{recipient_id}')

        socketio.emit('chat:mark_read_success', {
            'room_id': room_id,
            'unread_count': 0
        }, room=sid)

        logger.info(f"User {user_id} marked all messages as read in room {room_id}")

    @socketio.on('chat:edit_message')
    def handle_edit_message(data):
        """Редактирование сообщения через SocketIO"""
        sid = request.sid if hasattr(request, 'sid') else str(request)
        user_id = connected_users.get(sid)
        if not user_id:
            return

        message_id = data.get('message_id')
        new_content = data.get('content', '').strip()
        room_id = data.get('room_id')

        if not message_id or not new_content:
            return

        message = Message.query.get(message_id)
        if not message or message.sender_id != user_id:
            socketio.emit('chat:error', {'message': 'Cannot edit this message'}, room=sid)
            return

        from datetime import datetime
        time_diff = (datetime.utcnow() - message.created_at).total_seconds()
        if time_diff > 300:
            socketio.emit('chat:error', {'message': 'Cannot edit message after 5 minutes'}, room=sid)
            return

        message.content = new_content
        message.is_edited = True
        message.edited_at = datetime.utcnow()
        db.session.commit()

        room_name = f'chat_{room_id}'
        socketio.emit('chat:message_edited', {
            'message_id': message_id,
            'content': new_content,
            'edited_at': message.edited_at.isoformat(),
            'room_id': room_id
        }, room=room_name)

        logger.info(f"Message {message_id} edited by user {user_id}")