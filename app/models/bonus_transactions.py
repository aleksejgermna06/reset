from app import db
from datetime import datetime


class BonusTransaction(db.Model):
    __tablename__ = 'bonus_transactions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    amount = db.Column(db.Numeric(10, 2), nullable=False)
    balance_after = db.Column(db.Numeric(10, 2), nullable=False)

    type = db.Column(db.String(50), nullable=False)  # 'referral_earning', 'purchase', 'withdrawal', 'expired'
    status = db.Column(db.String(50), default='completed')  # pending, completed, failed, cancelled

    description = db.Column(db.String(500))
    reference_id = db.Column(db.Integer)

    extra_data = db.Column(db.JSON, default={})

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

    user = db.relationship('User', backref='bonus_transactions')

    def to_dict(self):
        return {
            'id': self.id,
            'amount': float(self.amount),
            'balance_after': float(self.balance_after),
            'type': self.type,
            'status': self.status,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }