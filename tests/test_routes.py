"""Route tests using FastAPI's TestClient."""
import pytest
from fastapi.testclient import TestClient
from api.main import app, _servers

VALID_KEY = "dev-secret-key"
AUTH = {"X-API-Key": VALID_KEY}


@pytest.fixture(autouse=True)
def clear_store():
    """Reset the in-memory store before each test."""
    _servers.clear()
    yield
    _servers.clear()


client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_metrics_ok():
    r = client.get("/metrics")
    assert r.status_code == 200
    assert "cpu_percent" in r.json()


def test_create_server_no_key():
    r = client.post("/servers", json={"name": "s1", "host": "localhost", "port": 9000})
    assert r.status_code == 403


def test_create_and_list_server():
    r = client.post(
        "/servers",
        json={"name": "s1", "host": "localhost", "port": 9000},
        headers=AUTH,
    )
    assert r.status_code == 201
    data = r.json()
    assert data["name"] == "s1"
    assert data["status"] == "unknown"

    r2 = client.get("/servers")
    assert r2.status_code == 200
    ids = [s["id"] for s in r2.json()]
    assert data["id"] in ids


def test_get_nonexistent_server():
    r = client.get("/servers/does-not-exist")
    assert r.status_code == 404


def test_delete_server():
    r = client.post(
        "/servers",
        json={"name": "tmp", "host": "localhost", "port": 7777},
        headers=AUTH,
    )
    server_id = r.json()["id"]
    r2 = client.delete(f"/servers/{server_id}", headers=AUTH)
    assert r2.status_code == 204
    assert client.get(f"/servers/{server_id}").status_code == 404


def test_port_validation():
    """Port out of range should be rejected."""
    r = client.post(
        "/servers",
        json={"name": "bad", "host": "localhost", "port": 99999},
        headers=AUTH,
    )
    assert r.status_code == 422
