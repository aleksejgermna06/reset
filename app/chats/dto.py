from flask_restx import fields, Namespace

chat_ns = Namespace('chats', description='Чаты и сообщения')

message_request = chat_ns.model('MessageRequest', {
    'content': fields.String(required=True, min_length=1, max_length=5000),
    'message_type': fields.String(enum=['text', 'image', 'file'], default='text'),
})

message_response = chat_ns.model('MessageResponse', {
    'id': fields.Integer,
    'room_id': fields.Integer,
    'sender_id': fields.Integer,
    'content': fields.String,
    'message_type': fields.String,
    'is_read': fields.Boolean,
    'is_edited': fields.Boolean,
    'created_at': fields.String,
})

chat_room_response = chat_ns.model('ChatRoomResponse', {
    'id': fields.Integer,
    'request_id': fields.Integer,
    'client_id': fields.Integer,
    'expert_id': fields.Integer,
    'status': fields.String,
    'last_message': fields.String,
    'last_message_at': fields.String,
    'unread': fields.Integer,
    'created_at': fields.String,
    'updated_at': fields.String,
})

messages_response = chat_ns.model('MessagesResponse', {
    'messages': fields.List(fields.Nested(message_response)),
    'total': fields.Integer,
    'page': fields.Integer,
    'per_page': fields.Integer,
    'pages': fields.Integer,
})

rooms_response = chat_ns.model('RoomsResponse', {
    'rooms': fields.List(fields.Nested(chat_room_response)),
    'total': fields.Integer,
    'page': fields.Integer,
    'per_page': fields.Integer,
    'pages': fields.Integer,
})