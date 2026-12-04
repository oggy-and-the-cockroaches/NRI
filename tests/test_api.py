import pytest
from fastapi.testclient import TestClient
from main import app, db
from database import DB


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    test_db = DB(str(tmp_path / "test_users.db"))
    monkeypatch.setattr("main.db", test_db)
    yield test_db


client = TestClient(app)


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_register_and_duplicate():
    res = client.post("/register", json={"name": "Ajay", "email": "ajay@example.com", "password": "secret123"})
    assert res.status_code == 201

    dup = client.post("/register", json={"name": "Ajay", "email": "ajay@example.com", "password": "secret123"})
    assert dup.status_code == 409


def test_login_and_me():
    client.post("/register", json={"name": "Ajay", "email": "ajay@example.com", "password": "secret123"})

    bad = client.post("/login", json={"email": "ajay@example.com", "password": "wrong"})
    assert bad.status_code == 401

    ok = client.post("/login", json={"email": "ajay@example.com", "password": "secret123"})
    assert ok.status_code == 200
    token = ok.json()["access_token"]

    me = client.get("/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["user"]["sub"] == "ajay@example.com"


def test_reset_password():
    client.post("/register", json={"name": "Ajay", "email": "ajay@example.com", "password": "secret123"})

    res = client.post("/reset-password", json={
        "email": "ajay@example.com",
        "current_password": "secret123",
        "new_password": "newsecret456",
    })
    assert res.status_code == 200

    login_new = client.post("/login", json={"email": "ajay@example.com", "password": "newsecret456"})
    assert login_new.status_code == 200
