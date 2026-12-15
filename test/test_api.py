"""Интеграционные тесты REST API (требуют PostgreSQL и Redis)."""
from tests.conftest import auth, login, register


def test_health(client):
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_swagger_available(client):
    assert client.get("/api/v1/docs").status_code == 200


def test_register_and_login(client):
    assert register(client, "u1@test.by", "user1").status_code in (200, 201)
    token = login(client, "u1@test.by")
    assert token


def test_register_weak_password_rejected(client):
    resp = register(client, "weak@test.by", "weak", password="weakpass")
    assert resp.status_code == 400


def test_login_wrong_password(client):
    register(client, "u2@test.by", "user2")
    resp = client.post("/api/v1/auth/login", json={"login": "u2@test.by", "password": "Wrong1234"})
    assert resp.status_code == 401


def test_requests_require_token(client):
    assert client.get("/api/v1/user/requests").status_code == 401


def test_client_cannot_use_expert_api(client):
    register(client, "client1@test.by", "client1")
    token = login(client, "client1@test.by")
    resp = client.get("/api/v1/experts/requests/available", headers=auth(token))
    assert resp.status_code == 403


def test_create_request_requires_description(client):
    register(client, "client2@test.by", "client2")
    token = login(client, "client2@test.by")
    resp = client.post("/api/v1/user/requests", data={"care_conditions": "{}"},
                       headers=auth(token), content_type="multipart/form-data")
    assert resp.status_code == 400
