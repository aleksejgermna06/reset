import pytest

def test_register_new_user(client):
    payload = {
        "email": "unique_detective@plants.com",
        "username": "plant_detective",
        "password": "strong_password123"
    }

    response = client.post('/auth/register', json=payload)

    print(f"\nServer: {response.get_json()}")

    assert response.status_code == 201

    data = response.get_json()
    assert data['user']['email'] == "unique_detective@plants.com"




@pytest.mark.parametrize("duplicate_field, payload", [
    #Почта уже занята
    ("email", {
        "email": "unique_detective@plants.com",
        "username": "another_user",
        "password": "password123"
    }),
    #Имя пользователя уже занято
    ("username", {
        "email": "completely_new@plants.com",
        "username": "plant_detective",
        "password": "password123"
    }),
])
def test_register_duplicate_error(client, duplicate_field, payload):
    client.post('/auth/register', json=payload)

    response = client.post('/auth/register', json=payload)

    assert response.status_code == 409
    assert "already exists" in response.json['error']
    print(f"\nУспешно отловлена ошибка дубликата по полю: {duplicate_field}")