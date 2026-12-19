from enum import Enum

class MessageType(str, Enum):
    TEXT = 'text'
    IMAGE = 'image'
    FILE = 'file'
    SYSTEM = 'system'

class RoomStatus(str, Enum):
    ACTIVE = 'active'
    CLOSED = 'closed'
    ARCHIVED = 'archived'


MAX_MESSAGE_LENGTH = 5000
MAX_LAST_MESSAGE_LENGTH = 200
DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 100
EDIT_TIME_LIMIT_SECONDS = 300