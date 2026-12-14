from app import create_app
from app.config import TestingConfig

def test_health_endpoint():
    app = create_app(TestingConfig)
    client = app.test_client()

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_not_found_returns_json():
    app = create_app(TestingConfig)
    client = app.test_client()

    response = client.get("/api/nonexistent")

    assert response.status_code == 404
    assert response.is_json