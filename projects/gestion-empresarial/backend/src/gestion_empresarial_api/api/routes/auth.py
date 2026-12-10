from typing import Annotated

from fastapi import APIRouter, Depends

from gestion_empresarial_api.api.dependencies import (
    AUTH_REQUIRED_RESPONSE,
    AUTH_UNAVAILABLE_RESPONSE,
    get_current_user,
)
from gestion_empresarial_api.schemas.auth import AuthenticatedUser

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.get(
    "/me",
    summary="Consultar la identidad autenticada",
    responses={401: AUTH_REQUIRED_RESPONSE, 503: AUTH_UNAVAILABLE_RESPONSE},
)
async def get_me(
    user: Annotated[AuthenticatedUser, Depends(get_current_user)],
) -> AuthenticatedUser:
    return user
