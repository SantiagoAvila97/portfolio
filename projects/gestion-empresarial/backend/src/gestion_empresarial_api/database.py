import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError


def load_database_url(variable_name: str = "DATABASE_URL") -> str:
    load_dotenv(dotenv_path=Path.cwd() / ".env")
    return os.getenv(variable_name, "").strip()


def create_database_engine(database_url: str | URL) -> Engine:
    return create_engine(
        database_url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10},
    )


def check_database_connection(engine: Engine) -> bool:
    with engine.connect() as connection:
        return connection.execute(text("SELECT 1")).scalar_one() == 1


def main() -> int:
    database_url = load_database_url()
    if not database_url:
        print(
            "Configura DATABASE_URL en el entorno o en el archivo .env local.",
            file=sys.stderr,
        )
        return 1

    try:
        engine = create_database_engine(database_url)
        try:
            connected = check_database_connection(engine)
        finally:
            engine.dispose()
    except (SQLAlchemyError, ValueError):
        print(
            "No se pudo comprobar la conexión. Revisa DATABASE_URL y el acceso a Supabase.",
            file=sys.stderr,
        )
        return 1

    if not connected:
        print("La consulta SELECT 1 devolvió un resultado inesperado.", file=sys.stderr)
        return 1

    print("Conexión correcta. SELECT 1 devolvió 1.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
