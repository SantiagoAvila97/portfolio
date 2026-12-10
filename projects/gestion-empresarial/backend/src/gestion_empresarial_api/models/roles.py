from uuid import UUID

from sqlalchemy import ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from gestion_empresarial_api.models.base import Base

ADMINISTRADOR = "administrador"
CONSULTA = "consulta"


class Rol(Base):
    __tablename__ = "roles"
    __table_args__ = {"schema": "gestion_empresarial"}

    nombre: Mapped[str] = mapped_column(String(32), primary_key=True)


class UsuarioRol(Base):
    __tablename__ = "usuario_roles"
    __table_args__ = {"schema": "gestion_empresarial"}

    # La migración referencia auth.users; el ORM no administra esa tabla de Supabase.
    usuario_id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    rol_nombre: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("gestion_empresarial.roles.nombre", ondelete="RESTRICT"),
        primary_key=True,
    )
