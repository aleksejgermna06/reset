from functools import wraps
from flask import jsonify, request
import redis
import os


class RateLimitService:

    def __init__(self):
        self.redis_client = redis.Redis(
            host=os.getenv('REDIS_HOST', 'redis'),
            port=int(os.getenv('REDIS_PORT', 6379)),
            decode_responses=True
        )

    def limit(self, limits: dict, key_prefix: str = 'rate_limit'):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                user_id = None
                if hasattr(request, 'user_id'):
                    user_id = request.user_id
                elif kwargs.get('user_id'):
                    user_id = kwargs.get('user_id')

                if not user_id:
                    return func(*args, **kwargs)

                for period, limit in limits.items():
                    key = f"{key_prefix}:{user_id}:{period}"
                    current = self.redis_client.get(key)

                    if current and int(current) >= limit:
                        return jsonify({
                            "error": "Rate limit exceeded",
                            "message": f"Превышен лимит: {limit} запросов в {period}"
                        }), 429

                result = func(*args, **kwargs)

                for period in limits.keys():
                    key = f"{key_prefix}:{user_id}:{period}"
                    self.redis_client.incr(key)

                    ttl_map = {'minute': 60, 'hour': 3600, 'day': 86400}
                    if period in ttl_map:
                        self.redis_client.expire(key, ttl_map[period])

                return result

            return wrapper

        return decorator