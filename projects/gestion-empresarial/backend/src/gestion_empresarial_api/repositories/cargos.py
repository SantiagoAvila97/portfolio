from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from gestion_empresarial_api.models.cargo import Cargo


def list_cargos(session: Session) -> Sequence[Cargo]:
    return session.scalars(select(Cargo).order_by(Cargo.id)).all()
