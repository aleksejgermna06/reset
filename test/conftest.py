import os

import pytest

from app import create_app, db
from app.models.user import Profile, User


@pytest.fixture(scope="session")
def app():
    os.environ["FLASK_ENV"] = "testing"

    app = create_app(config_name="testing")

    app.config.update(
        {
            "SQLALCHEMY_DATABASE_URI": "postgresql://postgres:1234@localhost:5432/plants_test",
            "TESTING": True,
            "JWT_SECRET_KEY": "test-secret",
        }
    )

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth_headers(client):
    payload = {
        "email": "fix@test.com",
        "username": "fixuser",
        "password": "Password123",
    }
    client.post("/auth/register", json=payload)
    login_res = client.post(
        "/auth/login", json={"login": "fixuser", "password": "Password123"}
    )

    if login_res.status_code == 200:
        token = login_res.json.get("access_token")
        return {"Authorization": f"Bearer {token}"}
    return {}


@pytest.fixture(autouse=True)
def clean_db(app):
    with app.app_context():
        db.session.query(Profile).delete()
        db.session.query(User).delete()
        db.session.commit()
