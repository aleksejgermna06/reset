import hashlib
import hmac
import json
import time
from collections import defaultdict, deque
from functools import wraps
from urllib.parse import parse_qsl

from flask import jsonify
from flask_jwt_extended import get_jwt_identity


def validate_init_data(init_data: str, bot_token: str, max_age: int = 3600, now=None):
    """Проверяет подпись Telegram WebApp initData. Возвращает dict пользователя или None."""
    if not init_data or not bot_token:
        return None
    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received = pairs.pop("hash", None)
    if not received:
        return None
    check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, received):
        return None
    try:
        age = (now or time.time()) - int(pairs.get("auth_date", 0))
        user = json.loads(pairs.get("user", "null"))
    except (ValueError, TypeError):
        return None
    if age > max_age or age < -60 or not isinstance(user, dict) or "id" not in user:
        return None
    return user


_hits = defaultdict(deque)


def rate_limit(limit: int, per: int):
    """Скользящее окно на пользователя. Хранится в памяти процесса:
    при нескольких воркерах замените на Redis."""
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            key = (get_jwt_identity(), fn.__name__)
            q, now = _hits[key], time.monotonic()
            while q and now - q[0] > per:
                q.popleft()
            if len(q) >= limit:
                return jsonify(error="rate_limited"), 429
            q.append(now)
            return fn(*a, **kw)
        return wrapper
    return deco


def sniff_image(raw: bytes):
    """Определяет тип по сигнатуре, а не по заголовку от клиента."""
    if raw[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if raw[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "image/webp"
    return None