from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any
from decimal import Decimal


@dataclass
class CreatePaymentDTO:
    """DTO для создания платежа"""
    request_id: int
    user_id: int
    payment_method: str
    amount: Decimal
    expert_id: int
    expert_amount: Decimal
    admin_fee: Decimal


@dataclass
class PaymentResponseDTO:
    """Ответ после создания платежа"""
    transaction_id: int
    amount: float
    payment_url: str
    expires_in: int
    message: str


@dataclass
class TransactionDTO:
    """DTO транзакции"""
    id: int
    request_id: int
    user_id: int
    expert_id: Optional[int]
    amount: float
    expert_amount: Optional[float]
    admin_fee: Optional[float]
    transaction_type: str
    status: str
    payment_method: Optional[str]
    created_at: Optional[str]
    paid_at: Optional[str]


@dataclass
class ExpertBalanceDTO:
    """DTO баланса эксперта"""
    expert_id: int
    total_earned: float
    available_balance: float
    pending_balance: float
    updated_at: Optional[str]


@dataclass
class WithdrawalRequestDTO:
    """DTO запроса на вывод"""
    id: int
    expert_id: int
    amount: float
    status: str
    payment_details: Optional[Dict]
    created_at: Optional[str]
    processed_at: Optional[str]
    rejection_reason: Optional[str]