from unittest.mock import Mock

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from gestion_empresarial_api import main
from gestion_empresarial_api.api.dependencies import get_session

PROJECT_URL = "https://project.example"
PUBLISHABLE_KEY = "sb_publishable_test"
USER_ID = "00000000-0000-4000-8000-000000000001"
AUTH_HEADER = {"Authorization": "Bearer test-access-token"}
LOCAL_CLIENT = {"base_url": "http://127.0.0.1:8000", "client": ("127.0.0.1", 50000)}


@pytest.fixture
def auth_app(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("SUPABASE_URL", PROJECT_URL)
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", PUBLISHABLE_KEY)
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "true")
    upstream = Mock(return_value=httpx.Response(200, json={"id": USER_ID, "email": "test@example.test"}))
    async_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream))
    client_factory = Mock(return_value=async_client)
    monkeypatch.setattr(main.httpx, "AsyncClient", client_factory)
    app = main.create_app()

    database = Mock(spec=Session)
    database.scalars.return_value.all.return_value = []
    session_called = Mock()

    def get_test_session():
        session_called()
        return database

    app.dependency_overrides[get_session] = get_test_session
    yield app, upstream, session_called
    client_factory.assert_called_once_with(timeout=5.0, follow_redirects=False, trust_env=False)
    assert async_client.is_closed


def test_me_verifies_token_remotely_and_returns_only_verified_id(auth_app):
    app, upstream, session_called = auth_app
    with TestClient(app, **LOCAL_CLIENT) as client:
        response = client.get("/api/auth/me", headers=AUTH_HEADER)

    assert response.status_code == 200
    assert response.json() == {"id": USER_ID}
    request = upstream.call_args.args[0]
    assert request.method == "GET"
    assert str(request.url) == PROJECT_URL + "/auth/v1/user"
    assert request.headers["apikey"] == PUBLISHABLE_KEY
    assert request.headers["Authorization"] == AUTH_HEADER["Authorization"]
    upstream.assert_called_once()
    session_called.assert_not_called()


@pytest.mark.parametrize(
    "headers",
    [{}, {"Authorization": "Basic something"}, {"Authorization": "Bearer"},
     {"Authorization": "Bearer token with spaces"},
     [("Authorization", "Bearer one"), ("Authorization", "Bearer two")]],
)
def test_me_rejects_missing_or_malformed_credentials_without_calling_supabase(auth_app, headers):
    app, upstream, _ = auth_app
    with TestClient(app, **LOCAL_CLIENT) as client:
        response = client.get("/api/auth/me", headers=headers)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert response.json() == {"detail": "Se requiere un access token válido."}
    upstream.assert_not_called()


@pytest.mark.parametrize(
    ("status_code", "error_code"),
    [(401, "bad_jwt"), (403, "session_expired"), (404, "user_not_found")],
)
def test_me_rejects_tokens_denied_by_supabase(auth_app, status_code, error_code):
    app, upstream, _ = auth_app
    upstream.return_value = httpx.Response(
        status_code, json={"error_code": error_code, "msg": "internal provider detail"}
    )
    with TestClient(app, **LOCAL_CLIENT) as client:
        response = client.get("/api/auth/me", headers=AUTH_HEADER)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert response.json() == {"detail": "Se requiere un access token válido."}


@pytest.mark.parametrize(
    "upstream_response",
    [
        httpx.Response(429),
        httpx.Response(500),
        httpx.Response(302, headers={"Location": "https://elsewhere.example"}),
        httpx.Response(401, json={"message": "Invalid API key"}),
        httpx.Response(200, json={"id": "not-a-uuid"}),
        httpx.Response(200, text="invalid JSON"),
    ],
)
def test_me_returns_generic_503_for_unusable_provider(auth_app, upstream_response):
    app, upstream, _ = auth_app
    upstream.return_value = upstream_response
    with TestClient(app, **LOCAL_CLIENT) as client:
        response = client.get("/api/auth/me", headers=AUTH_HEADER)

    assert response.status_code == 503
    assert response.json() == {"detail": "El servicio de autenticación no está disponible."}
    assert "WWW-Authenticate" not in response.headers
    upstream.assert_called_once()


@pytest.mark.parametrize("error", [httpx.ReadTimeout("internal"), httpx.ConnectError("internal")])
def test_me_returns_503_for_network_failures(auth_app, error):
    app, upstream, _ = auth_app
    upstream.side_effect = error
    with TestClient(app, **LOCAL_CLIENT) as client:
        response = client.get("/api/auth/me", headers=AUTH_HEADER)

    assert response.status_code == 503
    assert response.json() == {"detail": "El servicio de autenticación no está disponible."}


@pytest.mark.parametrize(
    ("url", "key"),
    [("", ""), ("http://project.example", PUBLISHABLE_KEY),
     (PROJECT_URL + "/different/path", PUBLISHABLE_KEY), (PROJECT_URL, "sb_secret_test")],
)
def test_invalid_auth_configuration_does_not_contact_provider_or_break_health(monkeypatch, url, key):
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("SUPABASE_URL", url)
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", key)
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "false")
    client_factory = Mock()
    monkeypatch.setattr(main.httpx, "AsyncClient", client_factory)

    with TestClient(main.create_app(), **LOCAL_CLIENT) as client:
        assert client.get("/api/health").json() == {"status": "ok"}
        assert client.get("/api/auth/me").status_code == 401
        assert client.get("/api/auth/me", headers=AUTH_HEADER).status_code == 503
    client_factory.assert_not_called()


@pytest.mark.parametrize(
    ("method", "path", "options"),
    [("GET", "/api/cargos", {}), ("GET", "/api/cargos/1", {}),
     ("POST", "/api/cargos", {"json": {"nombre": "Analista"}}),
     ("PATCH", "/api/cargos/1", {"json": {"activo": False}})],
)
def test_cargo_routes_authenticate_before_accessing_database(auth_app, method, path, options):
    app, upstream, session_called = auth_app
    upstream.return_value = httpx.Response(401, json={"error_code": "bad_jwt"})
    with TestClient(app, **LOCAL_CLIENT) as client:
        missing = client.request(method, path, **options)
        rejected = client.request(method, path, headers=AUTH_HEADER, **options)

    assert missing.status_code == rejected.status_code == 401
    assert rejected.headers["WWW-Authenticate"] == "Bearer"
    upstream.assert_called_once()
    session_called.assert_not_called()


def test_verified_user_can_list_cargos(auth_app):
    app, upstream, session_called = auth_app
    with TestClient(app, **LOCAL_CLIENT) as client:
        assert client.get("/api/health").status_code == 200
        upstream.assert_not_called()
        response = client.get("/api/cargos", headers=AUTH_HEADER)

    assert response.status_code == 200
    assert response.json() == []
    upstream.assert_called_once()
    session_called.assert_called_once()


def test_openapi_documents_bearer_on_protected_routes_only(auth_app):
    app, upstream, _ = auth_app
    with TestClient(app, **LOCAL_CLIENT) as client:
        spec = client.get("/openapi.json").json()

    assert spec["components"]["securitySchemes"]["SupabaseBearer"] == {
        "type": "http", "scheme": "bearer", "bearerFormat": "JWT"
    }
    for path, methods in {
        "/api/auth/me": ("get",),
        "/api/cargos": ("get", "post"),
        "/api/cargos/{id}": ("get", "patch"),
    }.items():
        for method in methods:
            operation = spec["paths"][path][method]
            assert operation["security"] == [{"SupabaseBearer": []}]
            assert "WWW-Authenticate" in operation["responses"]["401"]["headers"]
            assert "503" in operation["responses"]
    assert "security" not in spec["paths"]["/api/health"]["get"]
    upstream.assert_not_called()
