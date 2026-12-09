from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import DBAPIError, TimeoutError
from sqlalchemy.orm import Session

from gestion_empresarial_api.api.dependencies import DATABASE_UNAVAILABLE, get_session
from gestion_empresarial_api.models.cargo import Cargo
from gestion_empresarial_api.repositories.cargos import list_cargos
from gestion_empresarial_api.schemas.cargo import CargoResponse

router = APIRouter(tags=["Cargos"])


@router.get(
    "/cargos",
    response_model=list[CargoResponse],
    summary="Listar cargos",
    description="Devuelve todos los cargos, activos e inactivos, ordenados por ID ascendente.",
    responses={
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "description": "La consulta a PostgreSQL no está disponible.",
            "content": {
                "application/json": {
                    "schema": {
                        "type": "object",
                        "required": ["detail"],
                        "properties": {"detail": {"type": "string"}},
                    },
                    "example": {"detail": DATABASE_UNAVAILABLE},
                }
            },
        }
    },
)
def get_cargos(session: Annotated[Session, Depends(get_session)]) -> Sequence[Cargo]:
    try:
        return list_cargos(session)
    except (DBAPIError, TimeoutError):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=DATABASE_UNAVAILABLE,
        ) from None
