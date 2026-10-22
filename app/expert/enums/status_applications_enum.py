from enum import Enum

class StatusApplications(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"