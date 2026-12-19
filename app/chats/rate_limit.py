from app.models.rate_limit_logs import RateLimitLog
from datetime import datetime, timezone, timedelta


def check_rate_limit(user_id: int, action: str, window_seconds: int = 30, max_attempts: int = 1) -> bool:

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(seconds=window_seconds)

    recent_count = RateLimitLog.query.filter(
        RateLimitLog.user_id == user_id,
        RateLimitLog.action == action,
        RateLimitLog.timestamp > cutoff,
        RateLimitLog.blocked == False
    ).count()

    if recent_count >= max_attempts:
        RateLimitLog.log_request(user_id, action, blocked=True)
        return True

    RateLimitLog.log_request(user_id, action, blocked=False)
    return False