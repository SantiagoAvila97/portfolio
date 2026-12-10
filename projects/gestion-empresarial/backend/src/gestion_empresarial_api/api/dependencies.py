import re
from collections.abc import Callable, Iterator
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.exc import DBAPIError, TimeoutError
from sqlalchemy.orm import Session, sessionmaker

from gestion_empresarial_api.repositories.roles import list_user_roles
from gestion_empresarial_api.schemas.auth import AuthenticatedUser, AuthenticatedUserWithRoles
from gestion_empresarial_api.services.supabase_auth import AuthUnavailable, SupabaseAuth, TokenRejected

DATABASE_UNAVAILABLE = "La base de datos no está disponible."
AUTH_UNAVAILABLE = "El servicio de autenticación no está disponible."
AUTH_REQUIRED_RESPONSE = {
    "description": "Falta un access token válido de Supabase Auth.",
    "headers": {
        "WWW-Authenticate": {
            "description": "Esquema requerido para autenticarse.",
            "schema": {"type": "string", "example": "Bearer"},
        }
    },
}
ROLE_REQUIRED_RESPONSE = {"description": "El usuario no tiene un rol habilitado para la operación."}
bearer_scheme = HTTPBearer(auto_error=False, scheme_name="SupabaseBearer", bearerFormat="JWT")


async def get_current_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> AuthenticatedUser:
    if (
        credentials is None
        or len(request.headers.getlist("authorization")) != 1
        or not re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", credentials.credentials)
    ):
        raise _invalid_token()

    provider: SupabaseAuth | None = getattr(request.app.state, "auth_provider", None)
    try:
        if provider is None:
            raise AuthUnavailable
        return await provider.get_user(credentials.credentials)
    except TokenRejected:
        raise _invalid_token() from None
    except AuthUnavailable:
        raise HTTPException(status_code=503, detail=AUTH_UNAVAILABLE) from None


def _invalid_token() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Se requiere un access token válido.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def _session_factory(request: Request) -> sessionmaker[Session]:
    session_factory: sessionmaker[Session] | None = getattr(
        request.app.state, "session_factory", None
    )
    if session_factory is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=DATABASE_UNAVAILABLE,
        )
    return session_factory


def get_session(request: Request) -> Iterator[Session]:
    session_factory = _session_factory(request)
    with session_factory() as session:
        yield session


def get_user_with_roles(
    request: Request, user: Annotated[AuthenticatedUser, Depends(get_current_user)]
) -> AuthenticatedUserWithRoles:
    session_factory = _session_factory(request)
    try:
        # Cerrar la lectura de autorización antes de usar la sesión de cargos.
        with session_factory() as session:
            roles = list_user_roles(session, user.id)
    except (DBAPIError, TimeoutError):
        raise HTTPException(status_code=503, detail=DATABASE_UNAVAILABLE) from None
    return AuthenticatedUserWithRoles(id=user.id, roles=roles)


def require_roles(*allowed_roles: str) -> Callable[[AuthenticatedUserWithRoles], None]:
    allowed = frozenset(allowed_roles)

    def check(user: Annotated[AuthenticatedUserWithRoles, Depends(get_user_with_roles)]) -> None:
        if allowed.isdisjoint(user.roles):
            raise HTTPException(status_code=403, detail="No tienes permisos para esta operación.")

    return check
