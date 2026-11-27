from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_transform_upper():
    response = client.post("/api/transform",  json={"text": "Hello", "mode": "upper"},)
    assert response.status_code == 200
    assert response.json()['result'] == "HELLO"

def test_transform_rejects_empty_text() -> None:
    response = client.post("/api/transform", json={"text": "", "mode": "upper"},)
    assert response.status_code == 422

def test_transform_strip_whitespace():
    response = client.post("/api/transform", json={"text": " Hello ", "mode": "upper", "strip_whitespace": True},)
    assert response.status_code == 200
    assert response.json()['result'] == "HELLO"

def test_transform_no_strip_whitespace():
    response = client.post("/api/transform", json={"text": " Hello ", "mode": "upper", "strip_whitespace": False},)
    assert response.status_code == 200
    assert response.json()['result'] == " HELLO "
