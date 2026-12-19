from enum import Enum


class TransactionType(str, Enum):
    """Тип транзакции"""
    PAYMENT = "payment"
    EXPERT_EARNING = "expert_earning"
    ADMIN_FEE = "admin_fee"
    REFUND = "refund"


class TransactionStatus(str, Enum):
    """Статус транзакции"""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class PaymentMethod(str, Enum):
    """Способ оплаты"""
    CARD = "card"
    SBOL = "sbol"
    YOOMONEY = "yoomoney"