def register_api_namespaces(api):
    from app.routes import auth
    from app.routes import auth_refresh
    from app.routes.auth_ns import auth_ns
    from app.routes.health import health_ns
    from app.routes.requests import requests_ns
    from app.routes.uploads import uploads_ns

    api.add_namespace(health_ns, path="/health")
    api.add_namespace(auth_ns, path="/auth")
    api.add_namespace(requests_ns, path="/requests")
    api.add_namespace(uploads_ns, path="/uploads")
