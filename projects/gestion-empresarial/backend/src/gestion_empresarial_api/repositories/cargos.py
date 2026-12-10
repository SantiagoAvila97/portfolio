from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from gestion_empresarial_api.models.cargo import Cargo


def list_cargos(session: Session) -> Sequence[Cargo]:
    return session.scalars(select(Cargo).order_by(Cargo.id)).all()


def find_cargo(session: Session, cargo_id: int, *, for_update: bool = False) -> Cargo | None:
    return session.get(Cargo, cargo_id, with_for_update=for_update)


def save_cargo(session: Session, cargo: Cargo) -> None:
    session.add(cargo)
    session.flush()
    session.refresh(cargo)
