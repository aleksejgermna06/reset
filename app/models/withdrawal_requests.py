from app import db
from datetime import datetime

class WithdrawalRequest(db.Model):
    __tablename__ = "withdrawal_requests"

    id = db.Column(db.Integer, primary_key=True)
    expert_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(50), default="pending")

    payment_details = db.Column(db.JSON, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)
    rejection_reason = db.Column(db.String(500), nullable=True)

    expert = db.relationship("User", backref="withdrawals")

    def to_dict(self):
        return {
            "id": self.id,
            "expert_id": self.expert_id,
            "amount": float(self.amount) if self.amount else 0,
            "status": self.status,
            "payment_details": self.payment_details,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "processed_at": self.processed_at.isoformat() if self.processed_at else None,
            "rejection_reason": self.rejection_reason
        }


    def __repr__(self):
        return f"<WithdrawalRequest {self.id} - {self.status}>"