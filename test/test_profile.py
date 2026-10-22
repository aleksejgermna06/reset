def test_get_me_success(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert "profile" in response.json


def test_update_profile(client, auth_headers):
    new_data = {"full_name": "New Name", "phone": "123456"}
    response = client.put("/auth/profile", json=new_data, headers=auth_headers)
    assert response.status_code == 200
    assert response.json["full_name"] == "New Name"


def test_get_me_unauthorized(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
    assert "msg" in response.json
