from functools import wraps
from flask import request
from celery import current_app
from flask_jwt_extended import get_jwt_identity



def rate_limit(limit=10, window=60, by='user'):

    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if by == 'user':
                identifier = get_jwt_identity() or request.remote_addr
            else:
                identifier = request.remote_addr

            limiter = current_app.rate_limiter

            endpoint = f"{request.endpoint}_{f.__name__}"

            allowed, remaining = limiter.check(
                identifier=identifier,
                endpoint=endpoint,
                limit=limit,
                window=window
            )

            if not allowed:
                return {
                    'error': 'Rate limit exceeded',
                    'message': f'Лимит {limit} запросов за {window} секунд',
                    'retry_after': window
                }, 429

            return f(*args, **kwargs)

        return decorated

    return decorator