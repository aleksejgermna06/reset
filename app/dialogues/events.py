from flask_socketio import emit, join_room, leave_room
from flask import request
from flask_jwt_extended import decode_token
from datetime import datetime
from app.run import socketio
import logging

logger = logging.getLogger(__name__)


@socketio.on('connect')
def handle_connect():
    logger.info(f"Client connected")

    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '') if auth_header else None

    if token:
        try:
            decoded = decode_token(token)
            user_id = decoded.get('user_id')
            user_role = decoded.get('role', 'client')

            if user_id:
                join_room(f"user_{user_id}")
            join_room(f"role_{user_role}")

            logger.info(f"User {user_id} ({user_role}) joined rooms")
            emit('connected', {'user_id': user_id, 'role': user_role})
        except Exception as e:
            logger.error(f"Token decode error: {e}")
            emit('error', {'message': 'Invalid token'})
    else:
        join_room('guests')
        emit('connected', {'role': 'guest'})


@socketio.on('disconnect')
def handle_disconnect():
    logger.info(f"Client disconnected")


@socketio.on('join_request_room')
def handle_join_request_room(data):
    request_id = data.get('request_id')
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '') if auth_header else None

    if token and request_id:
        try:
            decoded = decode_token(token)
            user_id = decoded.get('user_id')

            room = f"request_{request_id}"
            join_room(room)

            logger.info(f"User {user_id} joined request room {request_id}")
            emit('joined', {'request_id': request_id}, room=room)

        except Exception as e:
            logger.error(f"Error joining request room: {e}")
            emit('error', {'message': str(e)})


@socketio.on('leave_request_room')
def handle_leave_request_room(data):
    request_id = data.get('request_id')
    room = f"request_{request_id}"
    leave_room(room)
    logger.info(f"User left request room {request_id}")


@socketio.on('send_message')
def handle_send_message(data):
    request_id = data.get('request_id')
    message = data.get('message')
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '') if auth_header else None

    if not token or not message or not request_id:
        emit('error', {'message': 'Missing required data'})
        return

    try:
        decoded = decode_token(token)
        user_id = decoded.get('user_id')
        username = decoded.get('username', 'User')
        user_role = decoded.get('role', 'client')

        room = f"request_{request_id}"

        emit('new_message', {
            'user_id': user_id,
            'username': username,
            'role': user_role,
            'message': message,
            'timestamp': datetime.utcnow().isoformat()
        }, room=room)

    except Exception as e:
        logger.error(f"Error sending message: {e}")
        emit('error', {'message': str(e)})


@socketio.on('typing')
def handle_typing(data):
    request_id = data.get('request_id')
    is_typing = data.get('is_typing', False)
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '') if auth_header else None

    if token and request_id:
        try:
            decoded = decode_token(token)
            username = decoded.get('username', 'User')

            room = f"request_{request_id}"

            emit('user_typing', {
                'username': username,
                'is_typing': is_typing
            }, room=room)

        except Exception as e:
            logger.error(f"Error sending typing status: {e}")


@socketio.on('test_notification')
def handle_test_notification(data):
    print(f"Test notification from client: {data}")
    emit('new_request', {
        'request_id': 999,
        'message': 'Test notification from server'
    }, broadcast=True)