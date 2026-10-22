from app import db
from datetime import datetime


class ReferralClick(db.Model):
    __tablename__ = 'referral_clicks'

    id = db.Column(db.Integer, primary_key=True)
    referral_code = db.Column(db.String(50), nullable=False)
    referrer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(500))

    converted = db.Column(db.Boolean, default=False)
    converted_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    referrer = db.relationship('User', foreign_keys=[referrer_id])
    converted_user = db.relationship('User', foreign_keys=[converted_user_id])