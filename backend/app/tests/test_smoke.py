from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert "uptime_sec" in r.json()

def test_register_login_me():
    # register
    r = client.post("/api/auth/register", json={"email": "a@b.com", "password": "x1234567"})
    assert r.status_code in (200, 201)
    # login (OAuth2PasswordRequestForm expects form-encoded)
    r = client.post("/api/auth/login", data={"username": "a@b.com", "password": "x1234567"})
    assert r.status_code == 200
    token = r.json()["access_token"]
    # me
    r = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    j = r.json()
    assert j["email"] == "a@b.com"
