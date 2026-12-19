from celery import shared_task
from app.models.idempotency_key import IdempotencyKey
from app.finance.webhook_dispatcher.service_webhook import WebhookService


@shared_task
def cleanup_expired_idempotency_keys():
    deleted = IdempotencyKey.cleanup_expired()
    return f"Deleted {deleted} expired idempotency keys"


@shared_task
def retry_dead_webhooks():
    count = WebhookService.retry_dead_webhooks()
    return f"Retried {count} dead webhooks"