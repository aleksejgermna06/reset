import base64
import json
import logging

import requests
from flask import current_app

from app import db
from app.models import ExpertResponse
from app.models.request import Request
from app.models.telegram_integrations import TelegramIntegration
from app.models.user_settings import UserSettings

log = logging.getLogger(__name__)

LEVELS = [(0, "Росток", 200), (200, "Садовод", 700), (700, "Знаток", 2000), (2000, "Детектив", 10000)]
LANGS, SPEEDS = ("ru", "en", "uz", "kz"), ("slow", "normal", "fast")


def accepted_price(request_id):
    r = ExpertResponse.query.filter_by(request_id=request_id, status="accepted").first()
    return float(r.price) if r and r.price else None


class ProfileService:
    @staticmethod
    def me(user):
        from app.referral_systems.service import ReferralService
        profile = ReferralService().get_or_create_profile(user.id)
        bonus = float(profile.bonus_balance) if profile else 0
        _, name, nxt = next(l for l in reversed(LEVELS) if bonus >= l[0])
        active = Request.query.filter_by(client_id=user.id).filter(
            Request.status.in_(["new", "expert_selected", "in_progress"])).count()
        return {"username": user.username, "bonus": bonus, "active": active, "level": name, "next": nxt}

    @staticmethod
    def get_settings(user):
        s = UserSettings.query.filter_by(user_id=user.id).first()
        if not s:
            s = UserSettings(user_id=user.id)
            db.session.add(s)
            db.session.commit()
        integ = TelegramIntegration.query.filter_by(user_id=user.id).first()
        return {"notifications": bool(integ and integ.is_active), "voice": bool(s.voice_notifications),
                "language": s.voice_language or "ru", "speed": s.voice_speed or "normal"}

    @staticmethod
    def update_settings(user, d):
        s = UserSettings.query.filter_by(user_id=user.id).first() or UserSettings(user_id=user.id)
        db.session.add(s)
        if "voice" in d:
            s.voice_notifications = bool(d["voice"])
        if d.get("language") in LANGS:
            s.voice_language = d["language"]
        if d.get("speed") in SPEEDS:
            s.voice_speed = d["speed"]
        if "notifications" in d:
            integ = TelegramIntegration.query.filter_by(user_id=user.id).first()
            if integ:
                integ.is_active = bool(d["notifications"])
        db.session.commit()
        return ProfileService.get_settings(user)


class RequestService:
    @staticmethod
    def list_for(user, limit=30):
        rows = Request.query.filter_by(client_id=user.id).order_by(Request.created_at.desc()).limit(limit).all()
        return [{"id": r.id, "description": r.description, "status": r.status,
                 "payment_status": r.payment_status, "price": accepted_price(r.id),
                 "created_at": r.created_at.strftime("%d.%m.%Y")} for r in rows]


class PaymentService:
    @staticmethod
    def invoice_link(user, request_id):
        req = Request.query.filter_by(id=request_id, client_id=user.id).first()
        price = accepted_price(request_id) if req else None
        if not req or not price:
            return None
        stars = max(1, round(price / current_app.config.get("BYN_PER_STAR", 0.05)))
        token = current_app.config["TELEGRAM_BOT_TOKEN"]
        r = requests.post(f"https://api.telegram.org/bot{token}/createInvoiceLink", json={
            "title": f"Заявка #{req.id}", "description": "Консультация эксперта",
            "payload": f"request_{req.id}",
            "currency": "XTR", "prices": [{"label": "Диагностика", "amount": stars}]}, timeout=10).json()
        return r.get("result") if r.get("ok") else None


PROMPT = ("Ты помощник по болезням комнатных и садовых растений. По фото дай предварительную оценку. "
          'Ответь ТОЛЬКО JSON: {"title": str, "confidence": int 0-100, "advice": [3 коротких совета], '
          '"suggest_expert": bool}. Если растения на фото нет: confidence=0, suggest_expert=false.')


class DiagnosisService:
    @staticmethod
    def analyze(raw: bytes, media_type: str):
        import anthropic
        cfg = current_app.config
        client = anthropic.Anthropic(api_key=cfg["ANTHROPIC_API_KEY"], timeout=30)
        msg = client.messages.create(
            model=cfg.get("MINIAPP_VISION_MODEL", "claude-sonnet-4-6"), max_tokens=600,
            messages=[{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": media_type,
                                             "data": base64.b64encode(raw).decode()}},
                {"type": "text", "text": PROMPT}]}])
        text = msg.content[0].text.strip()
        d = json.loads(text[text.find("{"): text.rfind("}") + 1])
        return {"title": str(d["title"])[:120], "confidence": max(0, min(100, int(d["confidence"]))),
                "advice": [str(a)[:200] for a in d["advice"]][:4],
                "suggest_expert": bool(d.get("suggest_expert", True))}
