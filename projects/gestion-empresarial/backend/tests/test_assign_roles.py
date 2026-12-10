from unittest.mock import MagicMock, Mock
from uuid import UUID

import pytest
from sqlalchemy.dialects import postgresql
from sqlalchemy.exc import IntegrityError

from gestion_empresarial_api import assign_roles

ADMIN_ID = UUID("00000000-0000-4000-8000-000000000001")
READER_ID = UUID("00000000-0000-4000-8000-000000000002")


def test_script_executes_one_repeatable_parameterized_insert():
    engine = Mock()
    context = engine.begin.return_value = MagicMock()
    connection = context.__enter__.return_value

    assign_roles.assign_roles(engine, ADMIN_ID, READER_ID)
    assign_roles.assign_roles(engine, ADMIN_ID, READER_ID)

    assert engine.begin.call_count == connection.execute.call_count == 2
    assert context.__exit__.call_args_list[0].args == (None, None, None)
    for call in connection.execute.call_args_list:
        compiled = call.args[0].compile(dialect=postgresql.dialect())
        assert "INSERT INTO gestion_empresarial.usuario_roles" in str(compiled)
        assert "ON CONFLICT (usuario_id, rol_nombre) DO NOTHING" in str(compiled)
        assert list(compiled.params.values()) == [ADMIN_ID, "administrador", READER_ID, "consulta"]
        assert str(ADMIN_ID) not in str(compiled)
        assert str(READER_ID) not in str(compiled)


def test_invalid_assignment_propagates_failure_to_transaction_context():
    engine = Mock()
    context = engine.begin.return_value = MagicMock()
    error = IntegrityError(None, None, RuntimeError("private database detail"))
    context.__enter__.return_value.execute.side_effect = error

    with pytest.raises(IntegrityError):
        assign_roles.assign_roles(engine, ADMIN_ID, READER_ID)

    assert context.__exit__.call_args.args[:2] == (IntegrityError, error)


@pytest.mark.parametrize("admin", ["not-a-uuid", str(READER_ID)])
def test_cli_rejects_invalid_or_repeated_uuid_before_using_database(monkeypatch, admin):
    load_database_url = Mock()
    monkeypatch.setattr(assign_roles, "load_database_url", load_database_url)
    monkeypatch.setattr(
        "sys.argv", ["assign_roles", "--administrador", admin, "--consulta", str(READER_ID)]
    )
    with pytest.raises(SystemExit) as result:
        assign_roles.main()

    assert result.value.code == 2
    load_database_url.assert_not_called()
