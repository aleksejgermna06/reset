from app import db
from app.models.referral_clicks import ReferralClick
from app.models.referral_profile import ReferralProfile
from app.referral_systems.repository import ReferralRepository
from app.referral_systems.enums.bonus_type import BonusTransactionType


class ReferralService:

    def __init__(self):
        self.repo = ReferralRepository()

    def get_or_create_profile(self, user_id, referrer_code=None, ip_address=None, user_agent=None):
        profile = self.repo.get_profile_by_user_id(user_id)
        if profile:
            return profile

        referrer_id = None
        if referrer_code:
            referrer = self.repo.get_profile_by_code(referrer_code)
            if referrer:
                referrer_id = referrer.user_id
                self.repo.increment_clicks(referrer_code, referrer_id, ip_address, user_agent)

        return self.repo.create_profile(user_id, referrer_id)

    def get_stats(self, user_id, base_url=None):
        profile = self.repo.get_profile_by_user_id(user_id)
        if not profile:
            return {'error': 'Profile not found'}, 404

        transactions = self.repo.get_transactions(user_id)
        referred_users = self.repo.get_referred_users(user_id)

        return {
            'referral_link': f"{base_url}/register?ref={profile.referral_code}" if base_url else None,
            'bonus_balance': float(profile.bonus_balance),
            'total_earned': float(profile.total_earned),
            'total_spent': float(profile.total_spent),
            'total_clicks': profile.total_clicks,
            'total_conversions': profile.total_conversions,
            'commission_percent': profile.commission_percent,
            'referred_users': [{'id': u.id, 'username': u.username, 'created_at': u.created_at.isoformat()} for u in
                               referred_users],
            'transactions': [{
                'id': t.id,
                'amount': float(t.amount),
                'balance_after': float(t.balance_after),
                'type': t.type,
                'description': t.description,
                'created_at': t.created_at.isoformat()
            } for t in transactions]
        }, 200

    def earn_bonus(self, user_id, amount, description, reference_id=None):
        if amount <= 0:
            return None
        return self.repo.update_balance(
            user_id, amount, BonusTransactionType.EARNED.value, description, reference_id
        )

    def spend_bonus(self, user_id, amount, description, reference_id=None):
        profile = self.repo.get_profile_by_user_id(user_id)
        if not profile or profile.bonus_balance < amount:
            return None
        return self.repo.update_balance(
            user_id, -amount, BonusTransactionType.SPENT.value, description, reference_id
        )

    def get_balance(self, user_id):
        profile = self.repo.get_profile_by_user_id(user_id)
        return float(profile.bonus_balance) if profile else 0.0

    def register_click(self, referral_code: str, ip: str = None, user_agent: str = None):
        profile = self.repo.get_profile_by_code(referral_code)

        if not profile:
            print(f"Profile not found for code: {referral_code}")
            return None

        print(f"Found profile for code: {referral_code}, user_id: {profile.user_id}")

        from datetime import datetime, timedelta
        from app.models.referral_clicks import ReferralClick

        time_threshold = datetime.utcnow() - timedelta(hours=24)
        existing = ReferralClick.query.filter(
            ReferralClick.referral_code == referral_code,
            ReferralClick.ip_address == ip,
            ReferralClick.created_at >= time_threshold
        ).first()

        if existing:
            print(f"Duplicate click from IP {ip} for code {referral_code} in last 24 hours")
            return profile

        try:
            click = ReferralClick(
                referral_code=referral_code,
                referrer_id=profile.user_id,
                ip_address=ip,
                user_agent=user_agent
            )
            db.session.add(click)

            profile.total_clicks = (profile.total_clicks or 0) + 1

            db.session.commit()
            print(f"Click registered successfully for code: {referral_code}. Total clicks: {profile.total_clicks}")

        except Exception as e:
            db.session.rollback()
            print(f"Error registering click: {e}")
            return None

        return profile