from enum import Enum


class TransactionType(str, Enum):
    """Тип транзакции"""
    PAYMENT = "payment"           # Оплата заявки клиентом
    EXPERT_EARNING = "expert_earning"   # Зачисление эксперту
    ADMIN_FEE = "admin_fee"       # Комиссия админу
    REFUND = "refund"             # Возврат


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