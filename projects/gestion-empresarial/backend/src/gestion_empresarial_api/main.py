import logging
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import AsyncExitStack, asynccontextmanager

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker

from gestion_empresarial_api.api.router import api_router
from gestion_empresarial_api.api.routes.cargos import write_router
from gestion_empresarial_api.database import create_database_engine, load_database_url
from gestion_empresarial_api.services.supabase_auth import SupabaseAuth, supabase_user_endpoint
from gestion_empresarial_api.settings import cors_allowed_origins, read_setting

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    application.state.session_factory = None
    application.state.auth_provider = None
    async with AsyncExitStack() as resources:
        database_url = load_database_url()
        if database_url:
            try:
                engine = create_database_engine(database_url)
            except (SQLAlchemyError, ValueError):
                logger.warning("No se pudo configurar el motor de PostgreSQL.")
            else:
                resources.callback(engine.dispose)
                application.state.session_factory = sessionmaker(bind=engine)

        publishable_key = read_setting("SUPABASE_PUBLISHABLE_KEY")
        user_endpoint = supabase_user_endpoint(read_setting("SUPABASE_URL"), publishable_key)
        if user_endpoint is not None:
            client = await resources.enter_async_context(
                httpx.AsyncClient(timeout=5.0, follow_redirects=False, trust_env=False)
            )
            application.state.auth_provider = SupabaseAuth(client, user_endpoint, publishable_key)

        try:
            yield
        finally:
            application.state.auth_provider = None
            application.state.session_factory = None


async def require_local_client(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    client = request.client
    if client is None or client.host not in {"127.0.0.1", "::1"}:
        return JSONResponse({"detail": "La aplicación solo admite acceso local."}, status_code=403)
    return await call_next(request)


def create_app() -> FastAPI:
    application = FastAPI(
        title="Gestión Empresarial API",
        description="Backend de gestión empresarial.",
        version="0.1.0",
        lifespan=lifespan,
        swagger_ui_parameters={"persistAuthorization": False},
    )
    application.include_router(api_router)
    if read_setting("CARGOS_DEV_WRITES_ENABLED").lower() == "true":
        application.add_middleware(
            TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"], www_redirect=False
        )
        application.middleware("http")(require_local_client)
        application.include_router(write_router, prefix="/api")
    # CORS queda por fuera de los controles locales para añadir headers incluso a sus rechazos.
    application.add_middleware(
        CORSMiddleware,
        allow_origins=cors_allowed_origins(),
        allow_methods=["GET", "POST", "PATCH"],
        allow_headers=["Authorization", "Content-Type"],
        expose_headers=["Location"],
        allow_credentials=False,
    )
    return application


app = create_app()
