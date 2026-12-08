from typing import Literal, TypedDict

from fastapi import APIRouter

router = APIRouter(tags=["Salud"])


class HealthResponse(TypedDict):
    status: Literal["ok"]


@router.get("/health", summary="Comprobar que la API responde")
async def get_health() -> HealthResponse:
    return {"status": "ok"}
