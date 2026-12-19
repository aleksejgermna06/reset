from enum import Enum

class WithdrawalStatus(str, Enum):
    """Статус вывода"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    REJECTED = "rejected"


class FinanceConstants:
    """Константы финансового модуля"""
    EXPERT_PERCENT = 70
    ADMIN_PERCENT = 30