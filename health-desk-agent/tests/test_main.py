from fastapi.testclient import TestClient
from app.config import settings
from main import app

client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    expected_response = {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "healthy",
        "docs_url": "/docs" if settings.debug else "disabled",
    }
    assert response.json() == expected_response
