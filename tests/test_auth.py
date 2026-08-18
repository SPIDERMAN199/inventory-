def test_login_success(client):
    response = client.post("/api/auth/login", data={"username": "testadmin@example.com", "password": "Password123"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "testadmin@example.com"

def test_login_invalid_password(client):
    response = client.post("/api/auth/login", data={"username": "testadmin@example.com", "password": "WrongPassword"})
    assert response.status_code == 401
    assert "Incorrect email or password" in response.json()["detail"]

def test_get_current_user(client, admin_auth_headers):
    response = client.get("/api/auth/me", headers=admin_auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "testadmin@example.com"
    assert data["role"] == "admin"

def test_unprotected_route_fails_without_token(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401
