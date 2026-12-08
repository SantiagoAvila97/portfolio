from fastapi import APIRouter

from gestion_empresarial_api.api.routes import health

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
