from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from gestion_empresarial_api.models.cargo import Cargo
from gestion_empresarial_api.repositories import cargos as repository
from gestion_empresarial_api.schemas.cargo import CargoCreate, CargoResponse, CargoUpdate


class CargoNotFound(Exception):
    pass


class CargoNameConflict(Exception):
    pass


def get_cargo(session: Session, cargo_id: int) -> Cargo:
    cargo = repository.find_cargo(session, cargo_id)
    if cargo is None:
        raise CargoNotFound
    return cargo


def create_cargo(session: Session, data: CargoCreate) -> CargoResponse:
    try:
        with session.begin():
            cargo = Cargo(nombre=data.nombre, descripcion=data.descripcion)
            repository.save_cargo(session, cargo)
            response = CargoResponse.model_validate(cargo)
    except IntegrityError as error:
        _raise_name_conflict(error)
        raise
    return response


def update_cargo(session: Session, cargo_id: int, data: CargoUpdate) -> CargoResponse:
    try:
        with session.begin():
            cargo = repository.find_cargo(session, cargo_id, for_update=True)
            if cargo is None:
                raise CargoNotFound

            for field, value in data.model_dump(exclude_unset=True).items():
                setattr(cargo, field, value)

            repository.save_cargo(session, cargo)
            response = CargoResponse.model_validate(cargo)
    except IntegrityError as error:
        _raise_name_conflict(error)
        raise
    return response


def _raise_name_conflict(error: IntegrityError) -> None:
    original = error.orig
    if getattr(original, "sqlstate", None) != "23505":
        return

    diagnostic = getattr(original, "diag", None)
    if (
        getattr(diagnostic, "schema_name", None) == "gestion_empresarial"
        and getattr(diagnostic, "table_name", None) == "cargos"
        and getattr(diagnostic, "constraint_name", None) == "cargos_nombre_key"
    ):
        raise CargoNameConflict from None
