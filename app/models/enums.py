from enum import Enum


class UserRole(str, Enum):
    CLIENT = "client"
    EXPERT = "expert"
    ADMIN = "admin"


class RequestStatus(str, Enum):
    NEW = "new"
    PROPOSALS_RECEIVED = "proposals_received"
    EXPERT_SELECTED = "expert_selected"
    IN_PROGRESS = "in_progress"
    DIAGNOSED = "diagnosed"
    CLOSED = "closed"
    FOLLOW_UP_NEEDED = "follow_up_needed"


class PaymentStatus(str, Enum):
    PAID = "paid"
    UNPAID = "unpaid"
    REFUNDED = "refunded"


class PhotoMlStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


def enum_values(enum_cls):
    return [e.value for e in enum_cls]
