def test_register_and_login(client):
    r = client.post("/api/auth/register", json={"name": "Alice", "email": "alice@test.com", "password": "Password123"})
    assert r.status_code == 201
    assert "access_token" in r.json()

    r2 = client.post("/api/auth/login", json={"email": "alice@test.com", "password": "Password123"})
    assert r2.status_code == 200


def test_duplicate_email_rejected(client):
    client.post("/api/auth/register", json={"name": "Bob", "email": "bob@test.com", "password": "Password123"})
    r = client.post("/api/auth/register", json={"name": "Bob2", "email": "bob@test.com", "password": "Password123"})
    assert r.status_code == 400


def test_invalid_login_rejected(client):
    client.post("/api/auth/register", json={"name": "Carl", "email": "carl@test.com", "password": "Password123"})
    r = client.post("/api/auth/login", json={"email": "carl@test.com", "password": "WrongPassword"})
    assert r.status_code == 401


def test_protected_route_requires_token(client):
    r = client.get("/api/auth/me")
    assert r.status_code == 401


def test_me_returns_current_user(client, auth_headers):
    r = client.get("/api/auth/me", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["email"] == "fixture@test.com"


def test_password_never_returned(client, auth_headers):
    r = client.get("/api/auth/me", headers=auth_headers)
    assert "password" not in r.json()
    assert "password_hash" not in r.json()
