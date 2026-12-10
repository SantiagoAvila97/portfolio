import logging
from collections.abc import AsyncIterator, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import URL
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker

from gestion_empresarial_api.api.router import api_router
from gestion_empresarial_api.database import create_database_engine, load_database_url

logger = logging.getLogger(__name__)


@asynccontextmanager
async def database_lifespan(
    application: FastAPI, database_url: str | URL
) -> AsyncIterator[None]:
    application.state.session_factory = None
    engine = None
    if database_url:
        try:
            engine = create_database_engine(database_url)
        except (SQLAlchemyError, ValueError):
            logger.warning("No se pudo configurar el motor de PostgreSQL.")
        else:
            application.state.session_factory = sessionmaker(bind=engine)

    try:
        yield
    finally:
        application.state.session_factory = None
        if engine is not None:
            engine.dispose()


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    async with database_lifespan(application, load_database_url()):
        yield


def create_app(
    *,
    lifespan: Callable[[FastAPI], AbstractAsyncContextManager[None]] = lifespan,
) -> FastAPI:
    application = FastAPI(
        title="Gestión Empresarial API",
        description="Backend de gestión empresarial.",
        version="0.1.0",
        lifespan=lifespan,
    )
    application.include_router(api_router)
    return application


app = create_app()
