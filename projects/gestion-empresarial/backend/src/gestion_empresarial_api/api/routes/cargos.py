from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response, status
from sqlalchemy.exc import DBAPIError, TimeoutError
from sqlalchemy.orm import Session

from gestion_empresarial_api.api.dependencies import (
    AUTH_REQUIRED_RESPONSE,
    AUTH_UNAVAILABLE,
    DATABASE_UNAVAILABLE,
    ROLE_REQUIRED_RESPONSE,
    get_session,
    require_roles,
)
from gestion_empresarial_api.models.cargo import Cargo
from gestion_empresarial_api.models.roles import ADMINISTRADOR, CONSULTA
from gestion_empresarial_api.repositories.cargos import list_cargos
from gestion_empresarial_api.schemas.cargo import CargoCreate, CargoResponse, CargoUpdate
from gestion_empresarial_api.services import cargos as service

router = APIRouter(
    tags=["Cargos"],
    dependencies=[Depends(require_roles(ADMINISTRADOR, CONSULTA))],
    responses={401: AUTH_REQUIRED_RESPONSE, 403: ROLE_REQUIRED_RESPONSE},
)
write_router = APIRouter(
    tags=["Cargos"],
    dependencies=[Depends(require_roles(ADMINISTRADOR))],
    responses={401: AUTH_REQUIRED_RESPONSE, 403: ROLE_REQUIRED_RESPONSE},
)
CargoId = Annotated[int, Path(gt=0, le=2**63 - 1)]
DatabaseSession = Annotated[Session, Depends(get_session)]

UNAVAILABLE_RESPONSE = {
    "description": "El servicio de autenticación o la consulta a PostgreSQL no está disponible.",
    "content": {
        "application/json": {
            "schema": {
                "type": "object",
                "required": ["detail"],
                "properties": {"detail": {"type": "string"}},
            },
            "examples": {
                "auth": {"value": {"detail": AUTH_UNAVAILABLE}},
                "database": {"value": {"detail": DATABASE_UNAVAILABLE}},
            },
        }
    },
}
NOT_FOUND_RESPONSE = {"description": "El cargo no existe."}
NAME_CONFLICT_RESPONSE = {"description": "El nombre del cargo ya existe."}


@contextmanager
def cargo_http_errors() -> Iterator[None]:
    try:
        yield
    except service.CargoNotFound:
        raise HTTPException(status_code=404, detail="El cargo no existe.") from None
    except service.CargoNameConflict:
        raise HTTPException(status_code=409, detail="El nombre del cargo ya existe.") from None
    except (DBAPIError, TimeoutError):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=DATABASE_UNAVAILABLE,
        ) from None


@router.get(
    "/cargos",
    response_model=list[CargoResponse],
    summary="Listar cargos",
    description="Devuelve todos los cargos ordenados por ID. Requiere administrador o consulta.",
    responses={503: UNAVAILABLE_RESPONSE},
)
def get_cargos(session: DatabaseSession) -> Sequence[Cargo]:
    with cargo_http_errors():
        return list_cargos(session)


@router.get(
    "/cargos/{id}",
    response_model=CargoResponse,
    summary="Consultar un cargo por ID",
    description="Incluye cargos inactivos. Requiere administrador o consulta.",
    responses={404: NOT_FOUND_RESPONSE, 503: UNAVAILABLE_RESPONSE},
)
def get_cargo(id: CargoId, session: DatabaseSession) -> Cargo:
    with cargo_http_errors():
        return service.get_cargo(session, id)


@write_router.post(
    "/cargos",
    response_model=CargoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un cargo (desarrollo local)",
    description="Requiere el rol administrador.",
    responses={
        201: {
            "headers": {
                "Location": {"description": "URL del cargo creado.", "schema": {"type": "string"}}
            }
        },
        409: NAME_CONFLICT_RESPONSE,
        503: UNAVAILABLE_RESPONSE,
    },
)
def create_cargo(data: CargoCreate, session: DatabaseSession, response: Response) -> CargoResponse:
    with cargo_http_errors():
        cargo = service.create_cargo(session, data)
    response.headers["Location"] = f"/api/cargos/{cargo.id}"
    return cargo


@write_router.patch(
    "/cargos/{id}",
    response_model=CargoResponse,
    summary="Actualizar un cargo (desarrollo local)",
    description="Modifica solo los campos enviados. Usa activo para desactivar o reactivar. Requiere administrador.",
    responses={404: NOT_FOUND_RESPONSE, 409: NAME_CONFLICT_RESPONSE, 503: UNAVAILABLE_RESPONSE},
)
def update_cargo(id: CargoId, data: CargoUpdate, session: DatabaseSession) -> CargoResponse:
    with cargo_http_errors():
        return service.update_cargo(session, id, data)
