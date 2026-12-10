import argparse
import sys
from uuid import UUID

from sqlalchemy import Engine
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from gestion_empresarial_api.database import create_database_engine, load_database_url
from gestion_empresarial_api.models.roles import ADMINISTRADOR, CONSULTA, UsuarioRol


def assign_roles(engine: Engine, administrador: UUID, consulta: UUID) -> None:
    statement = (
        insert(UsuarioRol)
        .values(
            [
                {"usuario_id": administrador, "rol_nombre": ADMINISTRADOR},
                {"usuario_id": consulta, "rol_nombre": CONSULTA},
            ]
        )
        .on_conflict_do_nothing(index_elements=[UsuarioRol.usuario_id, UsuarioRol.rol_nombre])
    )

    with engine.begin() as connection:
        connection.execute(statement)


def main() -> int:
    parser = argparse.ArgumentParser(description="Asignar roles a dos usuarios de Supabase Auth.")
    parser.add_argument("--administrador", type=UUID, required=True, help="UUID del administrador")
    parser.add_argument("--consulta", type=UUID, required=True, help="UUID del usuario de consulta")
    args = parser.parse_args()
    if args.administrador == args.consulta:
        parser.error("Los usuarios de prueba deben tener UUID distintos.")

    database_url = load_database_url()
    if not database_url:
        print("Configura DATABASE_URL para el proyecto autorizado.", file=sys.stderr)
        return 1

    engine = None
    try:
        engine = create_database_engine(database_url)
        assign_roles(engine, args.administrador, args.consulta)
    except (SQLAlchemyError, ValueError):
        print(
            "No se pudieron asignar los roles. Revisa la migración y los UUID.",
            file=sys.stderr,
        )
        return 1
    finally:
        if engine is not None:
            engine.dispose()

    print("Asignaciones de roles confirmadas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
