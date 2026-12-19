from enum import Enum

class OrderStatusFilter(str, Enum):
    ALL = "all"
    PENDING = "pending"
    ACCEPTED = "accepted"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    DECLINED = "declined"
    ACTIVE = "active"
    FINISHED = "finished"
    DIAGNOSED = "diagnosed"
    CLOSED = "closed"
