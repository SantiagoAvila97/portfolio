from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CargoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str = Field(max_length=100)
    descripcion: str | None
    activo: bool
    creado_en: datetime
