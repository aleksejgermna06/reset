import pytest
from app import create_app, db
from app.models.user import Profile, User


@pytest.fixture(scope='session')
def app():
    app = create_app(config_name="testing")

    app.config.update({
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "TESTING": True,
        "JWT_SECRET_KEY": "test-secret"
    })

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
        "password": "password123"
    }
    client.post('/auth/register', json=payload)
    login_res = client.post('/auth/login', json={"login": "fixuser", "password": "password123"})

    token = login_res.json['access_token']
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture(autouse=True)
def clean_db(app):
    with app.app_context():
        db.session.query(Profile).delete()
        db.session.query(User).delete()
        db.session.commit()