from enum import Enum


class RequestStatus(str, Enum):
    NEW = "new"
    PROPOSALS_RECEIVED = "proposals_received"
    EXPERT_SELECTED = "expert_selected"
    IN_PROGRESS = "in_progress"
    DIAGNOSED = "diagnosed"
    CLOSED = "closed"
    FOLLOW_UP_NEEDED = "follow_up_needed"
    COMPLETED = "completed"
    OPEN = "open"


class PaymentStatus(str, Enum):
    PAID = "paid"
    UNPAID = "unpaid"
    REFUNDED = "refunded"


class ResponseStatus(str, Enum):
    ACCEPTED = "accepted"
    APPROVED = "approved"
    DECLINED = "declined"
    COMPLETED = "completed"
    PENDING = "pending"
