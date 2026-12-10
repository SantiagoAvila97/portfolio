from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.dialects import postgresql
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateTable

from gestion_empresarial_api import main
from gestion_empresarial_api.models.cargo import Cargo


@pytest.fixture
def catalog_client(monkeypatch, make_authenticated_app):
    session = Session()
    monkeypatch.setattr(session, "scalars", Mock())
    monkeypatch.setattr(session, "close", Mock(wraps=session.close))
    engine = Mock()
    factory = Mock(return_value=session)
    create_engine = Mock(return_value=engine)
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "false")
    monkeypatch.setattr(main, "load_database_url", lambda: "url-de-prueba")
    monkeypatch.setattr(main, "create_database_engine", create_engine)
    monkeypatch.setattr(main, "sessionmaker", Mock(return_value=factory))

    with TestClient(make_authenticated_app()) as client:
        create_engine.assert_called_once_with("url-de-prueba")
        engine.connect.assert_not_called()
        yield client, session

    engine.dispose.assert_called_once_with()


def test_cargos_lists_active_and_inactive_rows(catalog_client):
    client, session = catalog_client
    timestamp = datetime(2026, 12, 9, 15, tzinfo=UTC)
    session.scalars.return_value.all.return_value = [
        Cargo(id=1, nombre="Analista", descripcion=None, activo=True, creado_en=timestamp),
        Cargo(
            id=2, nombre="Auxiliar", descripcion="Operaciones", activo=False, creado_en=timestamp
        ),
    ]

    response = client.get("/api/cargos")

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": 1,
            "nombre": "Analista",
            "descripcion": None,
            "activo": True,
            "creado_en": "2026-12-09T15:00:00Z",
        },
        {
            "id": 2,
            "nombre": "Auxiliar",
            "descripcion": "Operaciones",
            "activo": False,
            "creado_en": "2026-12-09T15:00:00Z",
        },
    ]
    session.scalars.assert_called_once()
    statement = session.scalars.call_args.args[0]
    assert statement.whereclause is None
    assert str(statement.compile(dialect=postgresql.dialect())).endswith(
        "FROM gestion_empresarial.cargos ORDER BY gestion_empresarial.cargos.id"
    )
    session.close.assert_called_once_with()


def test_cargos_returns_empty_list(catalog_client):
    client, session = catalog_client
    session.scalars.return_value.all.return_value = []

    response = client.get("/api/cargos")

    assert response.status_code == 200
    assert response.json() == []
    session.close.assert_called_once_with()


def test_cargos_unavailable_does_not_leak_database_error(catalog_client):
    client, session = catalog_client
    session.scalars.side_effect = OperationalError(None, None, RuntimeError("detalle interno"))

    response = client.get("/api/cargos")

    assert response.status_code == 503
    assert response.json() == {"detail": "La base de datos no está disponible."}
    assert client.get("/api/health").json() == {"status": "ok"}
    session.close.assert_called_once_with()


@pytest.mark.parametrize("database_url", ["", "url-inválida"])
def test_cargos_unavailable_without_valid_configuration(
    monkeypatch, database_url, make_authenticated_app
):
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "false")
    monkeypatch.setattr(main, "load_database_url", lambda: database_url)

    with TestClient(make_authenticated_app()) as client:
        assert client.get("/api/health").status_code == 200
        assert client.get("/api/cargos").status_code == 503


def test_openapi_documents_read_only_cargos_contract(monkeypatch):
    monkeypatch.setenv("CARGOS_DEV_WRITES_ENABLED", "false")
    response = TestClient(main.create_app()).get("/openapi.json")

    assert response.status_code == 200
    openapi = response.json()
    path = openapi["paths"]["/api/cargos"]
    assert set(path) == {"get"}
    success = path["get"]["responses"]["200"]["content"]["application/json"]["schema"]
    assert success["type"] == "array"
    assert success["items"]["$ref"] == "#/components/schemas/CargoResponse"
    unavailable = path["get"]["responses"]["503"]["content"]["application/json"]
    assert unavailable["schema"]["properties"]["detail"]["type"] == "string"
    fields = openapi["components"]["schemas"]["CargoResponse"]["properties"]
    assert set(fields) == {"id", "nombre", "descripcion", "activo", "creado_en"}
    assert fields["creado_en"]["format"] == "date-time"


def test_cargo_model_uses_postgresql_types_and_server_defaults():
    ddl = str(CreateTable(Cargo.__table__).compile(dialect=postgresql.dialect()))

    assert "CREATE TABLE gestion_empresarial.cargos" in ddl
    assert "id BIGINT GENERATED ALWAYS AS IDENTITY" in ddl
    assert "PRIMARY KEY (id)" in ddl
    assert "nombre VARCHAR(100) NOT NULL" in ddl
    assert "UNIQUE (nombre)" in ddl
    assert Cargo.__table__.c.descripcion.nullable
    assert "descripcion TEXT" in ddl
    assert "activo BOOLEAN DEFAULT true NOT NULL" in ddl
    assert "creado_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL" in ddl
