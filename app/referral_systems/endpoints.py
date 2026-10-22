from flask import request, redirect
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_restx import Resource, Namespace
from injector import inject

from app.referral_systems.service import ReferralService

referral_ns = Namespace('referral', description='Реферальная система')

@referral_ns.route('/link')
class ReferralLink(Resource):
    @inject
    def __init__(self, ref_service: ReferralService, *args, **kwargs):
        self._ref = ref_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    def get(self):
        user_id = get_jwt_identity()
        profile = self._ref.get_or_create_profile(user_id)

        if request.headers.get('X-Forwarded-Proto') == 'https' or 'trycloudflare.com' in request.host:
            scheme = 'https'
        else:
            scheme = request.scheme

        base_url = f"{scheme}://{request.host}".rstrip('/')

        return {
            'referral_code': profile.referral_code,
            'referral_link': f"{base_url}/register?ref={profile.referral_code}",
            'bonus_balance': float(profile.bonus_balance),
            'total_earned': float(profile.total_earned),
            'total_conversions': profile.total_conversions,
        }, 200

@referral_ns.route('/stats')
class ReferralStats(Resource):
    @inject
    def __init__(self, ref_service: ReferralService, *args, **kwargs):
        self._ref = ref_service
        super().__init__(*args, **kwargs)
    @jwt_required()
    def get(self):
        user_id = get_jwt_identity()
        base_url = request.host_url.rstrip('/')
        result, code = self._ref.get_stats(user_id, base_url)
        return result, code


@referral_ns.route('/balance')
class ReferralBalance(Resource):
    @inject
    def __init__(self, ref_service: ReferralService, *args, **kwargs):
        self._ref = ref_service
        super().__init__(*args, **kwargs)
    @jwt_required()
    def get(self):
        user_id = get_jwt_identity()
        balance = self._ref.get_balance(user_id)
        return {'balance': balance}, 200


@referral_ns.route('/ref/<string:code>')
class ReferralClickHandler(Resource):
    @inject
    def __init__(self, ref_service: ReferralService, *args, **kwargs):
        self._ref = ref_service
        super().__init__(*args, **kwargs)

    def get(self, code):

        profile = self._ref.register_click(
            referral_code=code,
            ip=request.remote_addr,
            user_agent=request.headers.get("User-Agent")
        )

        return redirect(f"/register?ref={code}")