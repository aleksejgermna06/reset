def register_api_namespaces(api):
    from app.health.endpoints import health_ns
    from app.requests.endpoints import requests_ns
    from app.uploads.endpoints import uploads_ns
    from app.expert.endpoints import response_ns
    from app.auth.endpoints import refresh_ns
    from app.auth.endpoints import auth_ns

    api.add_namespace(health_ns, path="/health")
    api.add_namespace(auth_ns, path="/auth")
    api.add_namespace(requests_ns, path="/user/requests")
    api.add_namespace(uploads_ns, path="/uploads")
    api.add_namespace(response_ns, path="/expert/requests")
    api.add_namespace(refresh_ns, path="/refresh")
