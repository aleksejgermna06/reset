from enum import Enum


class ResponseStatus(str, Enum):
    ACCEPTED = "accepted"
    APPROVED = "approved"
    DECLINED = "declined"
    COMPLETED = "completed"
    PENDING = "pending"

def enum_values(enum):
    return [e.value for e in enum]