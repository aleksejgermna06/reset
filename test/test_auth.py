import pytest


def test_register_new_user(client):
    payload = {
        "email": "unique_detective@plants.com",
        "username": "plant_detective",
        "password": "Strong_password123",
    }

    response = client.post("/auth/register", json=payload)

    print(f"\nServer: {response.get_json()}")

    assert response.status_code == 201

    data = response.get_json()
    assert data["user"]["email"] == "unique_detective@plants.com"


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "unique_detective", "username": "plant_detective", "password": ""},
        {"email": "unique_detective", "username": "", "password": "password"},
        {"email": "", "username": "plant_detective", "password": "password"},
    ],
)
def test_register_error_email(client, payload):
    response = client.post("/auth/register", json=payload)

    assert response.status_code == 400


@pytest.mark.parametrize(
    "duplicate_field, payload",
    [
        (
            "email",
            {
                "email": "unique_detective@plants.com",
                "username": "another_user",
                "password": "Password123",
            },
        ),
        (
            "username",
            {
                "email": "completely_new@plants.com",
                "username": "plant_detective",
                "password": "Password123",
            },
        ),
    ],
)
def test_register_duplicate_error(client, duplicate_field, payload):
    client.post("/auth/register", json=payload)

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 409
    assert "already exists" in response.json["error"]
    print(f"\nУспешно отловлена ошибка дубликата по полю: {duplicate_field}")


@pytest.mark.parametrize(
    "bad_email",
    [
        "plainaddress",
        "@no-user.com",
        "user@.com",
        "user@domain.",
        "user name@domain.com",
    ],
)
def test_register_invalid_email_format(client, bad_email):
    payload = {"email": bad_email, "username": "test_bot", "password": "Password123"}

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 400
    assert "email" in response.json.get("error", "").lower()


@pytest.mark.parametrize(
    "bad_password, error_snippet",
    [
        ("123", "at least 8 characters"),
        ("password", "at least one digit"),
        ("password123", "uppercase letter"),
        ("PASSWORD123", "lowercase letter"),
        ("Strong Password123", "spaces"),
    ],
)
def test_register_invalid_password_format(client, bad_password, error_snippet):
    payload = {
        "email": "password_test@test.com",
        "username": "pass_tester",
        "password": bad_password,
    }

    response = client.post("/auth/register", json=payload)

    assert response.status_code == 400

    error_msg = response.json.get("error", "").lower()
    assert error_snippet.lower() in error_msg
