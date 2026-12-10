from fastapi.testclient import TestClient

from gestion_empresarial_api.main import app

client = TestClient(app, base_url="http://127.0.0.1:8000", client=("127.0.0.1", 50000))


def test_health_returns_ok():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_swagger_ui_is_available():
    response = client.get("/docs")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "SwaggerUIBundle" in response.text
    assert "/openapi.json" in response.text


def test_openapi_documents_health():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    operation = response.json()["paths"]["/api/health"]["get"]
    assert "application/json" in operation["responses"]["200"]["content"]
