from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from gestion_empresarial_api.models.roles import UsuarioRol


def list_user_roles(session: Session, user_id: UUID) -> list[str]:
    statement = (
        select(UsuarioRol.rol_nombre)
        .where(UsuarioRol.usuario_id == user_id)
        .order_by(UsuarioRol.rol_nombre)
    )
    return list(session.scalars(statement))
