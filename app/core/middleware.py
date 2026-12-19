import time
from flask import request, g
from app.core.metrics import metrics


class MonitoringMiddleware:
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        start_time = time.time()

        def custom_start_response(status, headers, exc_info=None):
            status_code = int(status.split(' ')[0])
            if status_code >= 400:
                metrics.counter(
                    f'http_{status_code}_total',
                    f'HTTP {status_code} errors'
                )
            return start_response(status, headers, exc_info)

        return self.app(environ, custom_start_response)