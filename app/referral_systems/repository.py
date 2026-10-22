from app import db
from app.models.referral_profile import ReferralProfile
from app.models.bonus_transactions import BonusTransaction
from app.models.referral_clicks import ReferralClick



class ReferralRepository:

    @staticmethod
    def get_profile_by_user_id(user_id):
        return ReferralProfile.query.filter_by(user_id=user_id).first()

    @staticmethod
    def get_profile_by_code(self, referral_code: str):
        from app.models.referral_profile import ReferralProfile
        return ReferralProfile.query.filter_by(referral_code=referral_code).first()

    @staticmethod
    def create_profile(user_id, referrer_id=None):
        profile = ReferralProfile(user_id, referrer_id)
        db.session.add(profile)
        db.session.commit()
        return profile

    @staticmethod
    def update_balance(user_id, amount, transaction_type, description, reference_id=None):
        profile = ReferralRepository.get_profile_by_user_id(user_id)
        if not profile:
            return None

        old_balance = profile.bonus_balance
        new_balance = old_balance + amount

        profile.bonus_balance = new_balance
        if amount > 0:
            profile.total_earned += amount
        else:
            profile.total_spent += abs(amount)

        transaction = BonusTransaction(
            user_id=user_id,
            amount=amount,
            balance_after=new_balance,
            type=transaction_type,
            description=description,
            reference_id=reference_id
        )
        db.session.add(transaction)
        db.session.commit()

        return {'new_balance': new_balance, 'transaction': transaction}

    @staticmethod
    def increment_clicks(referral_code, referrer_id, ip_address, user_agent):
        click = ReferralClick(
            referral_code=referral_code,
            referrer_id=referrer_id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        db.session.add(click)

        profile = ReferralRepository.get_profile_by_user_id(referrer_id)
        if profile:
            profile.total_clicks += 1
        db.session.commit()
        return click

    @staticmethod
    def mark_conversion(referral_code, new_user_id):
        click = ReferralClick.query.filter_by(
            referral_code=referral_code,
            converted=False
        ).order_by(ReferralClick.created_at.desc()).first()

        if click:
            click.converted = True
            click.converted_user_id = new_user_id

            profile = ReferralRepository.get_profile_by_user_id(click.referrer_id)
            if profile:
                profile.total_conversions += 1
            db.session.commit()
            return click
        return None

    @staticmethod
    def get_transactions(user_id, limit=50):
        return BonusTransaction.query.filter_by(
            user_id=user_id
        ).order_by(BonusTransaction.created_at.desc()).limit(limit).all()

    @staticmethod
    def get_referred_users(user_id):
        profiles = ReferralProfile.query.filter_by(referrer_id=user_id).all()
        return [p.user for p in profiles if p.user]