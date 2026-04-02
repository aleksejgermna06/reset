import os

from celery import Celery


def make_celery() -> Celery:
    celery = Celery(
        __name__,
        broker=os.getenv("CELERY_BROKER_URL", "memory://"),
        backend=os.getenv("CELERY_RESULT_BACKEND", "cache+memory://"),
        include=["app.tasks.image_analysis"]
    )

    task_always_eager = os.getenv("CELERY_TASK_ALWAYS_EAGER", "true").lower() == "true"

    celery.conf.update(
        task_always_eager=task_always_eager,
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        timezone="UTC",
        enable_utc=True,
        task_ignore_result=task_always_eager,
    )
    return celery


celery = make_celery()

