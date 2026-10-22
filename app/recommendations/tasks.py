import logging
from celery import shared_task

from app.celery_app import celery

logger = logging.getLogger(__name__)


#@celery.task(name="recommendations.train_als")
@shared_task(
    name="recommendations.train_als",
    queue="training_queue",
    priority=7,
    max_retries=3,
    default_retry_delay=300,
    soft_time_limit=300,
    time_limit=600,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
)
def train_als_models():
    from app.recommendations.service import RecommendationService
    from app.recommendations.repository import RecommendationRepository

    service = RecommendationService(RecommendationRepository())
    result = service.refresh_models()
    logger.info("ALS training completed: %s", result)
    return result


#@celery.task(name="recommendations.invalidate_cache")
@shared_task(
    name="recommendations.invalidate_cache",
    queue="training_queue",
    priority=7,
    max_retries=3,
    default_retry_delay=300,
    soft_time_limit=300,
    time_limit=600,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
)
def invalidate_recommendation_cache(request_id: int = None, user_id: int = None):
    from app.recommendations.redis_cache import RecommendationRedisCache

    cache = RecommendationRedisCache()
    if request_id and user_id:
        cache.delete_pattern(f"rec:hybrid:{user_id}:{request_id}:*")
    else:
        cache.delete_pattern("rec:hybrid:*")
    return {"status": "ok"}
