from app import db
from datetime import datetime

class ExpertBalance(db.Model):
    __tablename__ = "expert_balances"

    id = db.Column(db.Integer, primary_key=True)
    expert_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)

    total_earned = db.Column(db.Numeric(10, 2), default=0.00)
    available_balance = db.Column(db.Numeric(10, 2), default=0.00)
    pending_balance = db.Column(db.Numeric(10, 2), default=0.00)

    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    expert = db.relationship("User", backref="balance")

    def __repr__(self):
        return f"<ExpertBalance expert_id={self.expert_id} balance={self.available_balance}>"