from datetime import UTC, datetime
from unittest.mock import Mock
from uuid import UUID

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from gestion_empresarial_api import main
from gestion_empresarial_api.api.dependencies import get_session
from gestion_empresarial_api.models.cargo import Cargo

PROJECT_URL = "https://project.example"
PUBLISHABLE_KEY = "sb_publishable_test"
USER_ID = "00000000-0000-4000-8000-000000000001"
AUTH_HEADER = {"Authorization": "Bearer test-access-token"}
LOCAL_CLIENT = {"base_url": "http://127.0.0.1:8000", "client": ("127.0.0.1", 50000)}


@pytest.fixture
def role_session(monkeypatch):
    session = Session()
    rows = Mock(return_value=["consulta"])

    def read_roles(statement):
        session.begin()
        return rows(statement)

    monkeypatch.setattr(session, "scalars", read_roles)
    monkeypatch.setattr(session, "close", Mock(wraps=session.close))
    monkeypatch.setattr(main, "load_database_url", lambda: "postgresql+psycopg://test@local/test")
    monkeypatch.setattr(main, "create_database_engine", Mock(return_value=Mock()))
    monkeypatch.setattr(main, "sessionmaker", Mock(return_value=Mock(return_value=session)))
    return session, rows


@pytest.fixture
def auth_app(monkeypatch, tmp_path, role_session):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("SUPABASE_URL", PROJECT_URL)
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", PUBLISHABLE_KEY)
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "true")
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "http://localhost:4200,http://127.0.0.1:4200")
    upstream = Mock(
        return_value=httpx.Response(
            200, json={"id": USER_ID, "email": "test@example.test", "roles": ["administrador"]}
        )
    )
    async_client = httpx.AsyncClient(transport=httpx.MockTransport(upstream))
    client_factory = Mock(return_value=async_client)
    monkeypatch.setattr(main.httpx, "AsyncClient", client_factory)
    app = main.create_app()

    database = Session()
    scalars = Mock()
    scalars.return_value.all.return_value = []
    timestamp = datetime(2026, 12, 9, 15, tzinfo=UTC)
    monkeypatch.setattr(database, "scalars", scalars)
    monkeypatch.setattr(database, "get", Mock(return_value=Cargo(
        id=1, nombre="Analista", descripcion=None, activo=True, creado_en=timestamp
    )))
    monkeypatch.setattr(database, "add", Mock())
    monkeypatch.setattr(database, "flush", Mock())

    def refresh(cargo):
        if cargo.id is None:
            cargo.id, cargo.activo, cargo.creado_en = 2, True, timestamp

    monkeypatch.setattr(database, "refresh", refresh)
    session_called = Mock()

    def get_test_session():
        authorization_session, _ = role_session
        assert authorization_session.close.called
        assert not authorization_session.in_transaction()
        assert authorization_session is not database
        session_called()
        with database:
            yield database

    app.dependency_overrides[get_session] = get_test_session
    yield app, upstream, session_called
    client_factory.assert_called_once_with(timeout=5.0, follow_redirects=False, trust_env=False)
    assert async_client.is_closed


def test_me_returns_verified_id_and_database_roles(auth_app, role_session):
    app, upstream, session_called = auth_app
    with TestClient(app, **LOCAL_CLIENT) as client:
        response = client.get("/api/auth/me", headers=AUTH_HEADER)

    assert response.status_code == 200
    assert response.json() == {"id": USER_ID, "roles": ["consulta"]}
    request = upstream.call_args.args[0]
    assert request.method == "GET"
    assert str(request.url) == PROJECT_URL + "/auth/v1/user"
    assert request.headers["apikey"] == PUBLISHABLE_KEY
    assert request.headers["Authorization"] == AUTH_HEADER["Authorization"]
    upstream.assert_called_once()
    session_called.assert_not_called()
    session, rows = role_session
    statement = rows.call_args.args[0]
    compiled = statement.compile()
    assert UUID(USER_ID) in compiled.params.values()
    assert str(compiled).endswith("ORDER BY gestion_empresarial.usuario_roles.rol_nombre")
    session.close.assert_called_once_with()


def test_me_returns_empty_roles_when_user_has_no_assignment(auth_app, role_session):
    app, _, session_called = auth_app
    _, rows = role_session
    rows.return_value = []
    with TestClient(app, **LOCAL_CLIENT) as client:
        response = client.get("/api/auth/me", headers=AUTH_HEADER)

    assert response.status_code == 200
    assert response.json() == {"id": USER_ID, "roles": []}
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
def test_cargo_routes_authenticate_before_accessing_database(
    auth_app, role_session, method, path, options
):
    app, upstream, session_called = auth_app
    upstream.return_value = httpx.Response(401, json={"error_code": "bad_jwt"})
    with TestClient(app, **LOCAL_CLIENT) as client:
        missing = client.request(method, path, **options)
        rejected = client.request(method, path, headers=AUTH_HEADER, **options)

    assert missing.status_code == rejected.status_code == 401
    assert rejected.headers["WWW-Authenticate"] == "Bearer"
    upstream.assert_called_once()
    role_session[1].assert_not_called()
    session_called.assert_not_called()


@pytest.mark.parametrize(
    ("roles", "statuses"),
    [
        (["administrador"], [200, 200, 201, 200]),
        (["consulta"], [200, 200, 403, 403]),
        ([], [403, 403, 403, 403]),
    ],
)
def test_cargo_role_matrix_and_session_isolation(auth_app, role_session, roles, statuses):
    app, upstream, session_called = auth_app
    authorization_session, rows = role_session
    rows.return_value = roles
    with TestClient(app, **LOCAL_CLIENT) as client:
        responses = [
            client.get("/api/cargos", headers=AUTH_HEADER),
            client.get("/api/cargos/1", headers=AUTH_HEADER),
            client.post("/api/cargos", headers=AUTH_HEADER, json={"nombre": "Supervisor"}),
            client.patch("/api/cargos/1", headers=AUTH_HEADER, json={"activo": False}),
        ]

    assert [response.status_code for response in responses] == statuses
    assert upstream.call_count == rows.call_count == authorization_session.close.call_count == 4
    assert session_called.call_count == sum(status < 400 for status in statuses)
    for response in responses:
        if response.status_code == 403:
            assert response.json() == {"detail": "No tienes permisos para esta operación."}
            assert "WWW-Authenticate" not in response.headers


def test_roles_query_failure_returns_generic_503_without_accessing_catalog(auth_app, role_session):
    app, _, session_called = auth_app
    session, rows = role_session
    rows.side_effect = OperationalError(None, None, RuntimeError("detalle privado"))
    with TestClient(app, **LOCAL_CLIENT) as client:
        me = client.get("/api/auth/me", headers=AUTH_HEADER)
        catalog = client.get("/api/cargos", headers=AUTH_HEADER)

    assert me.status_code == catalog.status_code == 503
    assert me.json() == catalog.json() == {"detail": "La base de datos no está disponible."}
    assert session.close.call_count == 2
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


def test_cors_preserves_authentication_roles_and_exposes_location(auth_app, role_session):
    app, upstream, session_called = auth_app
    _, rows = role_session
    origin_headers = {"Origin": "http://localhost:4200"}
    auth_headers = {**origin_headers, **AUTH_HEADER}
    with TestClient(app, **LOCAL_CLIENT) as client:
        payload = {"nombre": "Supervisor"}
        unauthorized = client.post("/api/cargos", headers=origin_headers, json=payload)
        forbidden = client.post("/api/cargos", headers=auth_headers, json=payload)
        rows.return_value = ["administrador"]
        created = client.post("/api/cargos", headers=auth_headers, json=payload)

    assert [unauthorized.status_code, forbidden.status_code, created.status_code] == [401, 403, 201]
    assert unauthorized.headers["WWW-Authenticate"] == "Bearer"
    assert created.headers["Location"] == "/api/cargos/2"
    assert created.headers["Access-Control-Expose-Headers"] == "Location"
    assert upstream.call_count == rows.call_count == 2
    session_called.assert_called_once()
    for response in (unauthorized, forbidden, created):
        assert response.headers["Access-Control-Allow-Origin"] == origin_headers["Origin"]
        assert "Access-Control-Allow-Credentials" not in response.headers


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
            if path.startswith("/api/cargos"):
                assert "403" in operation["responses"]
    assert spec["components"]["schemas"]["AuthenticatedUserWithRoles"]["properties"]["roles"] == {
        "items": {"type": "string"}, "type": "array", "title": "Roles"
    }
    assert "security" not in spec["paths"]["/api/health"]["get"]
    upstream.assert_not_called()
