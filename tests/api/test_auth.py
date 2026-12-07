def test_login_returns_token(client):
    r = client.post("/auth/login", json={"username": "admin", "password": "admin123"})
    assert r.status_code == 200
    assert r.json()["token"]


def test_wrong_password_returns_401(client):
    r = client.post("/auth/login", json={"username": "admin", "password": "wrong"})
    assert r.status_code == 401


def test_admin_routes_require_session(client):
    assert client.get("/inquiries").status_code == 401
    assert client.get("/bookings").status_code == 401
    assert client.patch("/inquiries/1", json={"status": "New"}).status_code == 401