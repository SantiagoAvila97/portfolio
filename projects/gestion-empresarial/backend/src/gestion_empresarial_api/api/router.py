from fastapi import APIRouter

from gestion_empresarial_api.api.routes import auth, cargos, health

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(cargos.router)
