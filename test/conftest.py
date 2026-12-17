"""Общие фикстуры автоматических тестов (pytest)."""
import os
import pytest

TEST_DB = os.environ.get("TEST_DATABASE_URL")
if not TEST_DB:
    pytest.skip("Не задана переменная TEST_DATABASE_URL", allow_module_level=True)

os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret-key")
os.environ.setdefault("DATABASE_URL", TEST_DB)

from app import create_app, db  # noqa: E402
from app.core.config import Config  # noqa: E402


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = TEST_DB


@pytest.fixture(scope="session")
def app():
    flask_app = create_app(TestConfig, enable_swagger=True)
    with flask_app.app_context():
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def auth_headers(client):
    register(client, "profile_user@test.by", "profile_user")
    token = login(client, "profile_user@test.by")
    return auth(token)


@pytest.fixture(autouse=True)
def _clean_db(app):
    with app.app_context():
        db.session.rollback()
    yield
    with app.app_context():
        db.session.rollback()
        for table in reversed(db.metadata.sorted_tables):
            db.session.execute(table.delete())
        db.session.commit()

@pytest.fixture()
def client(app):
    return app.test_client()


PASSWORD = "Test1234"


def register(client, email, username, role="client", password=PASSWORD):
    return client.post("/api/v1/auth/register", json={
        "email": email, "username": username, "password": password, "role": role})


def login(client, email, password=PASSWORD):
    resp = client.post("/api/v1/auth/login", json={"login": email, "password": password})
    assert resp.status_code == 200, resp.get_data(as_text=True)
    return resp.get_json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}