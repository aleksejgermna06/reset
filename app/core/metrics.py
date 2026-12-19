from prometheus_flask_exporter import PrometheusMetrics
from flask import request, jsonify
from functools import wraps
import time
from app import db

metrics = None


def init_metrics(app):
    global metrics
    metrics = PrometheusMetrics(app, group_by='endpoint')

    @metrics.counter('requests_total', 'Total requests count')
    def get_requests_count():
        return 1

    @metrics.histogram('request_duration_seconds', 'Request duration')
    def get_request_duration():
        return 1
 
    @metrics.counter('db_queries_total', 'Total DB queries')
    def get_db_queries_count():
        return len(db.session.queries) if hasattr(db.session, 'queries') else 0

    @metrics.gauge('celery_queue_length', 'Length of Celery queue')
    def get_celery_queue_length():
        from app.celery_app import celery
        try:
            from celery import current_app
            inspect = current_app.control.inspect()
            active = inspect.active()
            length = sum(len(tasks) for tasks in active.values()) if active else 0
            return length
        except:
            return 0

    return metrics


def track_request(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        start_time = time.time()

        response = f(*args, **kwargs)

        duration = time.time() - start_time
        status_code = response[1] if isinstance(response, tuple) else 200

        if hasattr(metrics, 'registry'):
            metrics.counter(
                f'http_{status_code}',
                f'HTTP {status_code} responses'
            )

        return response

    return decorated_function