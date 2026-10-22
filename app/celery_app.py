# import os
# from celery import Celery
# from celery.schedules import crontab
# from app import create_app
#
# celery = Celery(
#     __name__,
#     broker=os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0"),
#     backend=os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/1"),
#     include=[
#         "app.tasks.image_analysis",
#         "app.tasks.ml_retraining",
#         "app.tasks.notification_tasks",
#         "app.recommendations.tasks",
#     ],
# )
#
# task_always_eager = os.getenv("CELERY_TASK_ALWAYS_EAGER", "false").lower() == "true"
#
# celery.conf.update(
#     task_always_eager=task_always_eager,
#     task_serializer="json",
#     accept_content=["json"],
#     result_serializer="json",
#     timezone="UTC",
#     enable_utc=True,
#     task_ignore_result=task_always_eager,
#     broker_connection_retry_on_startup=True,
#     beat_schedule={
#         "train-recommendation-als": {
#             "task": "recommendations.train_als",
#             "schedule": 3600.0 * 6,
#         },
#         "retrain-ml-corrections-weekly": {
#             "task": "ml.retrain_corrections",
#             "schedule": crontab(hour=3, minute=0, day_of_week=1),
#         },
#     },
# )
#
#
# _app_instance = None
#
# def get_flask_app():
#     global _app_instance
#     if _app_instance is None:
#         _app_instance = create_app(enable_swagger=False)
#     return _app_instance
#
# class ContextTask(celery.Task):
#     def __call__(self, *args, **kwargs):
#         app = get_flask_app()
#         with app.app_context():
#             return self.run(*args, **kwargs)
#
# celery.Task = ContextTask

import os

from celery import Celery
from celery.schedules import crontab
from kombu import Exchange, Queue

from app import create_app

celery = Celery(
    __name__,
    broker=os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/1"),
)

celery.autodiscover_tasks(
    [
        "app.tasks.image_analysis",
        "app.tasks.ml_retraining",
        "app.tasks.notification_tasks",
        "app.recommendations.tasks",
        "app.tasks.payment_tasks",
        "app.tasks.model_training",
        "app.satellite.tasks",
    ]
)

task_always_eager = os.getenv("CELERY_TASK_ALWAYS_EAGER", "false").lower() == "true"

celery.conf.update(
    task_always_eager=task_always_eager,
    task_ignore_result=task_always_eager,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    broker_connection_retry_on_startup=True,
    broker_heartbeat=120,
    task_queue_max_priority=9,
    task_default_priority=5,
    broker_transport_options={
        "queue_order_strategy": "priority",
        "priority_steps": list(range(10)),
    },
    task_queues={
        "payment_queue": {
            "exchange": "payment",
            "routing_key": "payment",
            "queue_arguments": {"x-max-priority": 10},
        },
        "analysis_queue": {
            "exchange": "payment",
            "routing_key": "analysis",
            "queue_arguments": {"x-max-priority": 10},
        },
        "training_queue": {
            "exchange": "payment",
            "routing_key": "training",
            "queue_arguments": {"x-max-priority": 10},
        },
        "default": {
            "exchange": "payment",
            "routing_key": "default",
            "queue_arguments": {"x-max-priority": 10},
        },
    },
    task_default_queue="default",
    task_default_exchange="default",
    task_default_routing_key="default",
    task_routes={
        "app.tasks.payment_tasks.*": {
            "queue": "payment_queue",
            "routing_key": "payment",
        },
        "app.tasks.payment.*": {
            "queue": "payment_queue",
            "routing_key": "payment",
        },
        "app.tasks.image_analysis.*": {
            "queue": "analysis_queue",
            "routing_key": "analysis",
        },
        "app.tasks.ml_retraining.*": {
            "queue": "training_queue",
            "routing_key": "training",
        },
        "app.tasks.model_training.*": {
            "queue": "training_queue",
            "routing_key": "training",
        },
        "app.recommendations.*": {
            "queue": "training_queue",
            "routing_key": "training",
        },
        "recommendations.train_als": {
            "queue": "training_queue",
            "routing_key": "training",
        },
        "ml.retrain_corrections": {
            "queue": "training_queue",
            "routing_key": "training",
        },
    },
    task_default_retry_delay=60,
    task_max_retries=3,
    task_soft_time_limit=300,
    task_time_limit=600,
    task_time_limits={
        "payment_queue": (30, 60),
        "analysis_queue": (60, 120),
        "training_queue": (300, 600),
        "default": (120, 300),
    },
    result_expires=3600,
    task_track_started=True,
    task_send_sent_event=True,
    worker_send_task_events=True,
    result_compression="gzip",
    beat_schedule={
        "train-recommendation-als": {
            "task": "recommendations.train_als",
            "schedule": 3600.0 * 6,
            "options": {
                "queue": "training_queue",
                "priority": 7,
                "expires": 3600,
            },
        },
        "retrain-ml-corrections-weekly": {
            "task": "ml.retrain_corrections",
            "schedule": crontab(hour=3, minute=0, day_of_week=1),
            "options": {
                "queue": "training_queue",
                "priority": 8,
                "expires": 3600 * 12,
            },
        },
        "refresh-cache-daily": {
            "task": "app.tasks.notification_tasks.refresh_cache",
            "schedule": crontab(hour=2, minute=0),
            "options": {
                "queue": "default",
                "priority": 6,
            },
        },
        "check-failed-payments": {
            "task": "app.tasks.payment_tasks.check_failed_payments",
            "schedule": 300.0,  # Каждые 5 минут
            "options": {
                "queue": "payment_queue",
                "priority": 2,
            },
        },
    },
)

_app_instance = None


def get_flask_app():
    """Ленивая инициализация Flask-приложения"""
    global _app_instance
    if _app_instance is None:
        _app_instance = create_app(enable_swagger=False)
    return _app_instance


class ContextTask(celery.Task):
    """
    Кастомный класс задачи, который автоматически создает
    Flask-контекст при выполнении
    """

    def __call__(self, *args, **kwargs):
        app = get_flask_app()
        with app.app_context():
            return self.run(*args, **kwargs)


celery.Task = ContextTask

import warnings

from celery.exceptions import CDeprecationWarning

warnings.filterwarnings("ignore", category=CDeprecationWarning)


@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    """Дополнительная настройка после конфигурации"""
    pass


@celery.task(bind=True, name="celery.ping")
def ping(self):
    """Тестовая задача для проверки работы Celery"""
    return {"status": "pong", "worker": self.request.hostname}


import logging

logger = logging.getLogger(__name__)
logger.info("🚀 Celery приложение успешно сконфигурировано!")
logger.info(f"   Брокер: {celery.conf.broker_url}")
logger.info(f"   Бекенд: {celery.conf.result_backend}")
logger.info(f"   Очереди: {list(celery.conf.task_queues.keys())}")

print("\n" + "=" * 50)
print("✅ Celery сконфигурирован успешно!")
print(f"   • Брокер: Redis (БД 0)")
print(f"   • Бекенд: Redis (БД 1)")
print(f"   • Очереди: payment_queue, analysis_queue, training_queue, default")
print(f"   • Beat расписание: {len(celery.conf.beat_schedule)} задач")
print("=" * 50 + "\n")
