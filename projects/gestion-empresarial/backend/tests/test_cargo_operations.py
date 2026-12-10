from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError, OperationalError, TimeoutError
from sqlalchemy.orm import Session

from gestion_empresarial_api import main
from gestion_empresarial_api.api.dependencies import get_session
from gestion_empresarial_api.models.cargo import Cargo

DEVELOPMENT_DATABASE_URL = "postgresql+psycopg://developer@development.example/catalog"
LOCAL_CLIENT = {"base_url": "http://127.0.0.1:8000", "client": ("127.0.0.1", 50000)}
TIMESTAMP = datetime(2026, 12, 9, 15, tzinfo=UTC)


@pytest.fixture
def cargo_session(monkeypatch):
    session = Session()
    transactions = []
    event.listen(session, "after_commit", lambda _: transactions.append("commit"))
    event.listen(session, "after_rollback", lambda _: transactions.append("rollback"))
    monkeypatch.setattr(session, "get", Mock())
    monkeypatch.setattr(session, "add", Mock())
    monkeypatch.setattr(session, "flush", Mock())

    def refresh(cargo):
        if cargo.id is None:
            cargo.id = 6
            cargo.activo = True
            cargo.creado_en = TIMESTAMP

    monkeypatch.setattr(session, "refresh", Mock(side_effect=refresh))
    monkeypatch.setattr(session, "close", Mock(wraps=session.close))
    return session, transactions


@pytest.fixture
def write_client(monkeypatch, tmp_path, cargo_session, make_authenticated_app):
    session, transactions = cargo_session
    engine = Mock()
    create_engine = Mock(return_value=engine)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DATABASE_URL", DEVELOPMENT_DATABASE_URL)
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "true")
    monkeypatch.setattr(main, "create_database_engine", create_engine)
    monkeypatch.setattr(main, "sessionmaker", Mock(return_value=Mock(return_value=session)))

    with TestClient(make_authenticated_app(), **LOCAL_CLIENT) as client:
        create_engine.assert_called_once_with(DEVELOPMENT_DATABASE_URL)
        yield client, session, transactions

    engine.connect.assert_not_called()
    engine.dispose.assert_called_once_with()


@pytest.fixture
def read_client(monkeypatch, cargo_session, make_authenticated_app):
    session, transactions = cargo_session
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "false")
    application = make_authenticated_app()
    application.dependency_overrides[get_session] = lambda: session
    return TestClient(application), session, transactions


def existing_cargo(*, activo=True):
    return Cargo(
        id=1, nombre="Auxiliar", descripcion="Operaciones", activo=activo, creado_en=TIMESTAMP
    )


def integrity_error(*, constraint="cargos_nombre_key", sqlstate="23505"):
    original = ValueError("internal database detail")
    original.sqlstate = sqlstate
    original.diag = SimpleNamespace(
        schema_name="gestion_empresarial", table_name="cargos", constraint_name=constraint
    )
    return IntegrityError(None, None, original)


def test_get_cargo_includes_inactive_rows(read_client):
    client, session, transactions = read_client
    session.get.return_value = existing_cargo(activo=False)

    response = client.get("/api/cargos/1")

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "nombre": "Auxiliar",
        "descripcion": "Operaciones",
        "activo": False,
        "creado_en": "2026-12-09T15:00:00Z",
    }
    session.get.assert_called_once_with(Cargo, 1, with_for_update=False)
    assert transactions == []


def test_get_cargo_not_found(read_client):
    client, session, _ = read_client
    session.get.return_value = None
    assert client.get("/api/cargos/1").status_code == 404


@pytest.mark.parametrize("id_segment", ["0", "-1", "invalid", str(2**63)])
def test_get_cargo_validates_bigint_range(read_client, id_segment):
    client, session, _ = read_client
    assert client.get(f"/api/cargos/{id_segment}").status_code == 422
    session.get.assert_not_called()


def test_get_cargo_returns_generic_503(read_client):
    client, session, _ = read_client
    session.get.side_effect = OperationalError(None, None, RuntimeError("internal detail"))
    response = client.get("/api/cargos/1")
    assert response.status_code == 503
    assert response.json() == {"detail": "La base de datos no está disponible."}


def test_create_cargo_commits_and_returns_location(write_client):
    client, session, transactions = write_client

    response = client.post("/api/cargos", json={"nombre": "  Analista  "})

    assert response.status_code == 201
    assert response.headers["Location"] == "/api/cargos/6"
    assert response.json() == {
        "id": 6,
        "nombre": "Analista",
        "descripcion": None,
        "activo": True,
        "creado_en": "2026-12-09T15:00:00Z",
    }
    assert transactions == ["commit"]
    session.flush.assert_called_once_with()
    session.close.assert_called_once_with()


@pytest.mark.parametrize("body", [{}, {"nombre": None}, {"nombre": "  "}, {"nombre": "x" * 101},
                                 {"nombre": "Analista", "activo": False}])
def test_create_cargo_rejects_invalid_body(write_client, body):
    client, session, transactions = write_client
    assert client.post("/api/cargos", json=body).status_code == 422
    session.add.assert_not_called()
    assert transactions == []


def test_patch_cargo_updates_only_present_fields_and_locks_row(write_client):
    client, session, transactions = write_client
    cargo = existing_cargo()
    session.get.return_value = cargo

    response = client.patch("/api/cargos/1", json={"descripcion": None, "activo": False})
    assert response.status_code == 200
    assert response.json()["descripcion"] is None
    assert response.json()["activo"] is False
    assert response.json()["nombre"] == "Auxiliar"
    session.get.assert_called_once_with(Cargo, 1, with_for_update=True)

    response = client.patch("/api/cargos/1", json={"activo": True})
    assert response.status_code == 200
    assert response.json()["activo"] is True
    assert response.json()["descripcion"] is None
    assert transactions == ["commit", "commit"]


@pytest.mark.parametrize("body", [{}, {"nombre": None}, {"nombre": "  "}, {"nombre": "x" * 101},
                                 {"activo": None}, {"activo": "false"}, {"id": 2}])
def test_patch_cargo_rejects_invalid_body(write_client, body):
    client, session, transactions = write_client
    assert client.patch("/api/cargos/1", json=body).status_code == 422
    session.get.assert_not_called()
    assert transactions == []


def test_patch_missing_cargo_rolls_back(write_client):
    client, session, transactions = write_client
    session.get.return_value = None
    assert client.patch("/api/cargos/1", json={"activo": False}).status_code == 404
    assert transactions == ["rollback"]
    session.flush.assert_not_called()


@pytest.mark.parametrize(("method", "path"), [("POST", "/api/cargos"), ("PATCH", "/api/cargos/1")])
def test_duplicate_from_postgresql_returns_409_and_rolls_back(write_client, method, path):
    client, session, transactions = write_client
    session.get.return_value = existing_cargo()
    session.flush.side_effect = integrity_error()

    response = client.request(method, path, json={"nombre": "Duplicado"})

    assert response.status_code == 409
    assert response.json() == {"detail": "El nombre del cargo ya existe."}
    assert transactions == ["rollback"]
    assert not session.in_transaction()


@pytest.mark.parametrize(
    "error", [integrity_error(constraint="cargos_pkey"), integrity_error(sqlstate="23502"),
              TimeoutError("internal pool detail")]
)
def test_other_write_failures_return_503_and_rollback(write_client, error):
    client, session, transactions = write_client
    session.flush.side_effect = error
    response = client.post("/api/cargos", json={"nombre": "Analista"})
    assert response.status_code == 503
    assert response.json() == {"detail": "La base de datos no está disponible."}
    assert transactions == ["rollback"]


def test_commit_failure_does_not_publish_success(write_client):
    client, session, transactions = write_client

    def fail_commit(_):
        raise OperationalError(None, None, RuntimeError("internal database detail"))

    event.listen(session, "before_commit", fail_commit)
    response = client.post("/api/cargos", json={"nombre": "Analista"})
    assert response.status_code == 503
    assert "Location" not in response.headers
    assert transactions == ["rollback"]


@pytest.mark.parametrize("value", [None, "false", "1", "invalid"])
def test_writes_are_disabled_unless_explicitly_enabled(monkeypatch, tmp_path, value):
    monkeypatch.chdir(tmp_path)
    if value is None:
        monkeypatch.delenv("CARGOS_DEV_WRITES_ENABLED", raising=False)
    else:
        monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", value)
    client = TestClient(main.create_app(), **LOCAL_CLIENT)
    paths = client.get("/openapi.json").json()["paths"]
    assert set(paths["/api/cargos"]) == {"get"}
    assert set(paths["/api/cargos/{id}"]) == {"get"}
    assert client.post("/api/cargos", json={"nombre": "Analista"}).status_code == 405
    assert client.patch("/api/cargos/1", json={"activo": False}).status_code == 405


def test_single_openapi_documents_read_and_write_contracts(write_client):
    client, _, _ = write_client
    spec = client.get("/openapi.json").json()
    assert set(spec["paths"]["/api/cargos"]) == {"get", "post"}
    assert set(spec["paths"]["/api/cargos/{id}"]) == {"get", "patch"}
    assert "Location" in spec["paths"]["/api/cargos"]["post"]["responses"]["201"]["headers"]
    patch_schema = spec["components"]["schemas"]["CargoUpdate"]
    assert patch_schema["minProperties"] == 1
    assert patch_schema["properties"]["activo"]["type"] == "boolean"
    assert client.get("/docs").status_code == 200


@pytest.mark.parametrize(
    ("client_address", "host", "expected_status"),
    [("192.0.2.10", "127.0.0.1:8000", 403), ("127.0.0.1", "remote.example", 400)],
)
def test_writes_enabled_requires_local_client_and_host(
    monkeypatch, client_address, host, expected_status
):
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "true")
    application = main.create_app()
    session_provider = Mock()
    application.dependency_overrides[get_session] = session_provider
    client = TestClient(application, base_url=LOCAL_CLIENT["base_url"], client=(client_address, 50000))

    response = client.post("/api/cargos", headers={"Host": host}, json={"nombre": "Analista"})

    assert response.status_code == expected_status
    session_provider.assert_not_called()


def test_dotenv_enables_writes_unless_process_environment_overrides_it(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text("CARGOS_DEV_WRITES_ENABLED=true\n", encoding="utf-8")
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "false")
    monkeypatch.delenv("CARGOS_DEV_WRITES_ENABLED")
    enabled = TestClient(main.create_app(), **LOCAL_CLIENT).get("/openapi.json").json()
    assert "post" in enabled["paths"]["/api/cargos"]

    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "false")
    disabled = TestClient(main.create_app(), **LOCAL_CLIENT).get("/openapi.json").json()
    assert set(disabled["paths"]["/api/cargos"]) == {"get"}
