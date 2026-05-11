import os
from celery import Celery

celery = Celery(
    __name__,
    broker=os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/0"),
    include=["app.tasks.image_analysis",
             "app.tasks.notification_tasks" ]
)

task_always_eager = os.getenv("CELERY_TASK_ALWAYS_EAGER", "false").lower() == "true"

celery.conf.update(
    task_always_eager=task_always_eager,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_ignore_result=task_always_eager,
)