from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from sqlalchemy import URL, make_url
from sqlalchemy.exc import ArgumentError

from gestion_empresarial_api.api.routes.cargos import write_router
from gestion_empresarial_api.database import load_database_url
from gestion_empresarial_api.main import create_app, database_lifespan

LOCAL_HOSTS = {"localhost": "127.0.0.1", "127.0.0.1": "127.0.0.1", "::1": "::1"}
LOCAL_URL_ERROR = (
    "Configura CARGOS_DEV_DATABASE_URL con un PostgreSQL local y sin parámetros de URL."
)


def local_database_url(value: str) -> URL:
    try:
        url = make_url(value)
    except (ArgumentError, ValueError):
        raise RuntimeError(LOCAL_URL_ERROR) from None

    address = LOCAL_HOSTS.get(url.host or "")
    if (
        address is None
        or url.drivername != "postgresql+psycopg"
        or not url.database
        or not url.username
        or url.query
    ):
        raise RuntimeError(LOCAL_URL_ERROR)

    return url.set(host=address, port=url.port if url.port is not None else 5432).update_query_dict(
        {"hostaddr": address}
    )


@asynccontextmanager
async def dev_lifespan(application: FastAPI) -> AsyncIterator[None]:
    url = local_database_url(load_database_url("CARGOS_DEV_DATABASE_URL"))
    async with database_lifespan(application, url):
        yield


def create_dev_app() -> FastAPI:
    application = create_app(lifespan=dev_lifespan)
    application.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1"])
    application.include_router(write_router, prefix="/api")
    return application


if __name__ == "__main__":
    uvicorn.run(create_dev_app(), host="127.0.0.1", port=8001, proxy_headers=False)
