import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker

from gestion_empresarial_api.api.router import api_router
from gestion_empresarial_api.database import create_database_engine, load_database_url

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    application.state.session_factory = None
    engine = None
    database_url = load_database_url()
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


app = FastAPI(
    title="Gestión Empresarial API",
    description="Backend de gestión empresarial.",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(api_router)
