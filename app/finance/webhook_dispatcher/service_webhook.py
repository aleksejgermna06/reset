import requests
from datetime import datetime, timezone
from typing import Dict, Optional
import logging

from app import db
from app.models.webhook_event import WebhookEvent
from app.celery_app import celery

logger = logging.getLogger(__name__)


class WebhookService:

    @staticmethod
    def create_webhook(event_type: str, payload: Dict, url: str) -> WebhookEvent:
        webhook = WebhookEvent(
            event_type=event_type,
            payload=payload,
            url=url,
            status='pending',
            attempts=0
        )
        webhook.calculate_next_retry()

        db.session.add(webhook)
        db.session.commit()

        WebhookService.dispatch_webhook.delay(webhook.id)

        return webhook

    @staticmethod
    @celery.task(bind=True, max_retries=3)
    def dispatch_webhook(task_self, webhook_id: int):
        webhook = WebhookEvent.query.get(webhook_id)

        if not webhook:
            logger.error(f"Webhook {webhook_id} not found")
            return

        if webhook.status == 'success':
            return

        if webhook.attempts >= webhook.max_attempts:
            webhook.status = 'dead'
            webhook.completed_at = datetime.now(timezone.utc)
            db.session.commit()
            logger.error(f"Webhook {webhook_id} moved to dead letter queue after {webhook.attempts} attempts")
            return

        try:
            response = WebhookService._send_webhook(
                webhook.url,
                webhook.event_type,
                webhook.payload
            )

            if response.get('success'):
                webhook.status = 'success'
                webhook.completed_at = datetime.now(timezone.utc)
                db.session.commit()
                logger.info(f"Webhook {webhook_id} delivered successfully")
                return

        except Exception as e:
            logger.error(f"Webhook {webhook_id} failed: {str(e)}")
            webhook.last_error = str(e)

        webhook.attempts += 1
        webhook.calculate_next_retry()
        db.session.commit()

        WebhookService.dispatch_webhook.apply_async(
            args=[webhook_id],
            eta=webhook.next_retry_at
        )

    @staticmethod
    def _send_webhook(url: str, event_type: str, payload: Dict) -> Dict:
        try:
            response = requests.post(
                url,
                json={
                    "event": event_type,
                    "data": payload,
                    "timestamp": datetime.now(timezone.utc).isoformat()
                },
                headers={"Content-Type": "application/json"},
                timeout=10
            )

            if response.status_code in [200, 201, 202]:
                return {"success": True, "status_code": response.status_code}
            else:
                return {"success": False, "status_code": response.status_code}

        except requests.exceptions.Timeout:
            return {"success": False, "error": "Timeout"}
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "Connection error"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    @staticmethod
    def retry_dead_webhooks() -> int:
        dead_webhooks = WebhookEvent.query.filter_by(status='dead').all()

        for webhook in dead_webhooks:
            webhook.status = 'pending'
            webhook.attempts = 0
            webhook.calculate_next_retry()
            db.session.commit()

            WebhookService.dispatch_webhook.delay(webhook.id)

        return len(dead_webhooks)