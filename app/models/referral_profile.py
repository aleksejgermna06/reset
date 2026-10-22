from app import db
from datetime import datetime
import hashlib
import secrets


class ReferralProfile(db.Model):
    __tablename__ = 'referral_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)

    referrer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    referral_code = db.Column(db.String(50), unique=True, index=True, nullable=False)

    bonus_balance = db.Column(db.Numeric(10, 2), default=0.0)
    total_earned = db.Column(db.Numeric(10, 2), default=0.0)
    total_spent = db.Column(db.Numeric(10, 2), default=0.0)
    total_clicks = db.Column(db.Integer, default=0)
    total_conversions = db.Column(db.Integer, default=0)


    is_active = db.Column(db.Boolean, default=True)
    commission_percent = db.Column(db.Integer, default=10)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    referrer = db.relationship('User', foreign_keys=[referrer_id], backref='referred_profiles')
    user = db.relationship('User', foreign_keys=[user_id], backref='referral_profile')

    def __init__(self, user_id, referrer_id=None):
        self.user_id = user_id
        self.referrer_id = referrer_id
        self.referral_code = self.generate_referral_code(user_id)

    @staticmethod
    def generate_referral_code(user_id):
        """Генерация уникального реферального кода"""
        salt = secrets.token_hex(4)
        code = hashlib.blake2b(f"{user_id}{salt}".encode(), digest_size=8).hexdigest()
        return code[:12]  # берем первые 12 символов

    def update_stats(self, earned_amount=0, spent_amount=0):
        if earned_amount > 0:
            self.total_earned += earned_amount
            self.bonus_balance += earned_amount
        if spent_amount > 0:
            self.total_spent += spent_amount
            self.bonus_balance -= spent_amount
        self.updated_at = datetime.utcnow()

    def to_dict(self, base_url=None):
        result = {
            'user_id': self.user_id,
            'referral_code': self.referral_code,
            'bonus_balance': float(self.bonus_balance),
            'total_earned': float(self.total_earned),
            'total_spent': float(self.total_spent),
            'total_clicks': self.total_clicks,
            'total_conversions': self.total_conversions,
            'commission_percent': self.commission_percent,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

        if base_url:
            result['referral_link'] = f"{base_url}/ref/{self.referral_code}"
            result['referral_url'] = f"{base_url}/register?ref={self.referral_code}"

        if self.referrer_id:
            result['referrer_id'] = self.referrer_id

        return result

    def __repr__(self):
        return f'<ReferralProfile user_id={self.user_id} code={self.referral_code}>'