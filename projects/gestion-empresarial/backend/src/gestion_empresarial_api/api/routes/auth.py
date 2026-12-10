from typing import Annotated

from fastapi import APIRouter, Depends

from gestion_empresarial_api.api.dependencies import (
    AUTH_REQUIRED_RESPONSE,
    get_user_with_roles,
)
from gestion_empresarial_api.schemas.auth import AuthenticatedUserWithRoles

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.get(
    "/me",
    summary="Consultar la identidad autenticada y sus roles",
    responses={
        401: AUTH_REQUIRED_RESPONSE,
        503: {"description": "El servicio de autenticación o la consulta de roles no está disponible."},
    },
)
async def get_me(
    user: Annotated[AuthenticatedUserWithRoles, Depends(get_user_with_roles)],
) -> AuthenticatedUserWithRoles:
    return user
