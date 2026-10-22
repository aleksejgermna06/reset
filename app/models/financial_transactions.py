from app import db
from datetime import datetime

class FinancialTransaction(db.Model):
    __tablename__ = "financial_transactions"

    id = db.Column(db.Integer, primary_key=True)

    request_id = db.Column(db.Integer, db.ForeignKey("requests.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    expert_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    amount = db.Column(db.Numeric(10, 2), nullable=False)
    expert_amount = db.Column(db.Numeric(10, 2), nullable=True)
    admin_fee = db.Column(db.Numeric(10, 2), nullable=True)

    transaction_type = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), default="pending")
    payment_method = db.Column(db.String(50), nullable=True)

    payment_id = db.Column(db.String(255), nullable=True)
    payment_url = db.Column(db.String(500), nullable=True)

    transaction_metadata = db.Column(db.JSON, default={})

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    paid_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)

    request = db.relationship("Request", backref="transactions")
    user = db.relationship("User", foreign_keys=[user_id], backref="payments")
    expert = db.relationship("User", foreign_keys=[expert_id], backref="expert_payments")

    telegram_charge_id = db.Column(db.String(255), nullable=True)
    telegram_stars_amount = db.Column(db.Integer, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "request_id": self.request_id,
            "user_id": self.user_id,
            "expert_id": self.expert_id,
            "amount": float(self.amount) if self.amount else 0,
            "expert_amount": float(self.expert_amount) if self.expert_amount else 0,
            "admin_fee": float(self.admin_fee) if self.admin_fee else 0,
            "transaction_type": self.transaction_type,
            "status": self.status,
            "payment_method": self.payment_method,
            "payment_id": self.payment_id,
            "payment_url": self.payment_url,
            "transaction_metadata": self.transaction_metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "paid_at": self.paid_at.isoformat() if self.paid_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }

    def __repr__(self):
        return f"<FinancialTransaction {self.id} - {self.transaction_type}>"