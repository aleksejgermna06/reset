from enum import Enum

class BonusTransactionType(Enum):
    EARNED = 'earned'
    SPENT = 'spent'
    EXPIRED = 'expired'

class BonusStatus(Enum):
    PENDING = 'pending'
    COMPLETED = 'completed'
    FAILED = 'failed'
    CANCELLED = 'cancelled'