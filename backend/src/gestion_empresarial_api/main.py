from fastapi import FastAPI

from gestion_empresarial_api.api.router import api_router

app = FastAPI(
    title="Gestión Empresarial API",
    description="Backend de gestión empresarial.",
    version="0.1.0",
)
app.include_router(api_router)
