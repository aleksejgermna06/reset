from enum import Enum

class TransactionType(str, Enum):
    INCOME = "income"
    WITHDRAWAL = "withdrawal"
    REFUND = "refund"


class TransactionStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"