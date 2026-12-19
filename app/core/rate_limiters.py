import time
from functools import wraps
from flask import request, jsonify, current_app
from redis import Redis


class SimpleRateLimiter:

    def __init__(self, redis_client=None):
        self.redis = redis_client
        self.memory = {}

    def _get_key(self, identifier, endpoint):
        return f"rl:{endpoint}:{identifier}"

    def check(self, identifier, endpoint, limit, window):
        now = time.time()
        key = self._get_key(identifier, endpoint)

        if self.redis:
            pipe = self.redis.pipeline()
            pipe.zremrangebyscore(key, 0, now - window)
            pipe.zcard(key)
            count = pipe.execute()[1]

            if count >= limit:
                return False, limit - count

            self.redis.zadd(key, {str(now): now})
            self.redis.expire(key, window)
            return True, limit - count - 1
        else:
            if key not in self.memory:
                self.memory[key] = []

            self.memory[key] = [t for t in self.memory[key] if t > now - window]

            if len(self.memory[key]) >= limit:
                return False, 0

            self.memory[key].append(now)
            return True, limit - len(self.memory[key]) - 1

    def limit(self, limit=10, window=60, by='ip'):

        def decorator(f):
            @wraps(f)
            def decorated(*args, **kwargs):
                if by == 'ip':
                    identifier = request.remote_addr
                elif by == 'user':
                    from flask_jwt_extended import get_jwt_identity
                    identifier = get_jwt_identity() or request.remote_addr
                else:
                    identifier = by

                endpoint = request.endpoint or request.path

                allowed, remaining = self.check(identifier, endpoint, limit, window)

                if not allowed:
                    return jsonify({
                        'error': 'Too many requests',
                        'message': f'Лимит {limit} запросов за {window} секунд',
                        'retry_after': window
                    }), 429

                return f(*args, **kwargs)

            return decorated

        return decorator


def init_rate_limiter(app):
    try:
        redis_client = Redis(
            host=app.config.get('REDIS_HOST', 'redis'),
            port=app.config.get('REDIS_PORT', 6379),
            db=5,
            decode_responses=True,
            socket_connect_timeout=2
        )
        redis_client.ping()
        limiter = SimpleRateLimiter(redis_client)
        app.logger.info("Rate limiter with Redis enabled")
    except:
        limiter = SimpleRateLimiter()
        app.logger.warning("Rate limiter with in-memory storage (no Redis)")

    app.rate_limiter = limiter
    return limiter