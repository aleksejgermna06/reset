from functools import wraps
from flask import request
from app.models.idempotency_key import IdempotencyKey

class IdempotencyService:

    @staticmethod
    def idempotent(key_generator=None, ttl_hours=24):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                idempotency_key = request.headers.get('Idempotency-Key')

                if not idempotency_key:
                    return func(*args, **kwargs)

                existing = IdempotencyKey.get(idempotency_key)

                if existing:
                    return existing.response

                result = func(*args, **kwargs)

                IdempotencyKey.create(
                    key=idempotency_key,
                    response=result,
                    ttl_hours=ttl_hours
                )

                return result

            return wrapper

        return decorator