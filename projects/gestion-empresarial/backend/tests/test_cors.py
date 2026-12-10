import pytest
from fastapi.testclient import TestClient

from gestion_empresarial_api import main

LOCAL_ORIGINS = ("http://localhost:4200", "http://127.0.0.1:4200")
OTHER_ORIGIN = "http://localhost:4300"


@pytest.fixture
def cors_app(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", ", ".join(LOCAL_ORIGINS))
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "true")
    return main.create_app()


def local_client(app):
    return TestClient(app, base_url="http://127.0.0.1:8000", client=("127.0.0.1", 50000))


@pytest.mark.parametrize("origin", LOCAL_ORIGINS)
def test_allowed_origins_on_actual_responses(cors_app, origin):
    response = local_client(cors_app).get("/api/health", headers={"Origin": origin})

    assert response.status_code == 200
    assert response.headers["Access-Control-Allow-Origin"] == origin
    assert "Origin" in response.headers["Vary"]
    assert "Access-Control-Allow-Credentials" not in response.headers


def test_unlisted_origin_cannot_read_actual_responses(cors_app):
    response = local_client(cors_app).get("/api/health", headers={"Origin": OTHER_ORIGIN})

    assert response.status_code == 200
    assert "Access-Control-Allow-Origin" not in response.headers


@pytest.mark.parametrize(("method", "path"), [
    ("GET", "/api/cargos"), ("POST", "/api/cargos"), ("PATCH", "/api/cargos/1"),
])
def test_preflight_succeeds_without_token_or_database(cors_app, method, path):
    response = local_client(cors_app).options(
        path,
        headers={
            "Origin": LOCAL_ORIGINS[0],
            "Access-Control-Request-Method": method,
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["Access-Control-Allow-Origin"] == LOCAL_ORIGINS[0]
    assert set(response.headers["Access-Control-Allow-Methods"].split(", ")) == {
        "GET", "POST", "PATCH"
    }
    assert {"authorization", "content-type"} <= {
        name.strip().lower() for name in response.headers["Access-Control-Allow-Headers"].split(",")
    }
    assert "Access-Control-Allow-Credentials" not in response.headers


@pytest.mark.parametrize(
    ("origin", "method", "request_headers"),
    [(OTHER_ORIGIN, "POST", "authorization"),
     (LOCAL_ORIGINS[0], "DELETE", "authorization"),
     (LOCAL_ORIGINS[0], "PATCH", "x-custom-header")],
)
def test_preflight_rejects_unlisted_origins_methods_and_headers(
    cors_app, origin, method, request_headers
):
    response = local_client(cors_app).options(
        "/api/cargos/1",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": method,
            "Access-Control-Request-Headers": request_headers,
        },
    )

    assert response.status_code == 400
    if origin == OTHER_ORIGIN:
        assert "Access-Control-Allow-Origin" not in response.headers


@pytest.mark.parametrize(("peer", "host", "status_code"), [
    ("192.0.2.8", "127.0.0.1", 403), ("127.0.0.1", "external.example", 400),
])
def test_local_access_restrictions_still_apply_and_rejections_include_cors(
    cors_app, peer, host, status_code
):
    client = TestClient(cors_app, base_url="http://127.0.0.1:8000", client=(peer, 50000))
    response = client.post(
        "/api/cargos", headers={"Origin": LOCAL_ORIGINS[0], "Host": host}, json={"nombre": "Cargo"}
    )

    assert response.status_code == status_code
    assert response.headers["Access-Control-Allow-Origin"] == LOCAL_ORIGINS[0]


@pytest.mark.parametrize("setting", ["*", "http://*.example", "null", "https://example.test/path"])
def test_invalid_origins_fail_at_app_creation(monkeypatch, setting):
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", setting)
    with pytest.raises(ValueError, match="CORS_ALLOWED_ORIGINS"):
        main.create_app()


def test_missing_configuration_disallows_cross_origin_access(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("CORS_ALLOWED_ORIGINS", raising=False)
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "false")
    response = local_client(main.create_app()).get("/api/health", headers={"Origin": LOCAL_ORIGINS[0]})

    assert response.status_code == 200
    assert "Access-Control-Allow-Origin" not in response.headers
