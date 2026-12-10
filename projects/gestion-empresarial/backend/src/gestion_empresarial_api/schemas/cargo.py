from datetime import datetime
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StringConstraints,
    field_validator,
    model_validator,
)
from pydantic.json_schema import SkipJsonSchema

CargoName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class CargoCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: CargoName
    descripcion: str | None = None


class CargoUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"minProperties": 1})

    nombre: CargoName | SkipJsonSchema[None] = Field(default_factory=lambda: None)
    descripcion: str | None = None
    activo: StrictBool | SkipJsonSchema[None] = Field(default_factory=lambda: None)

    @field_validator("nombre", "activo", mode="before")
    @classmethod
    def reject_null(cls, value: object) -> object:
        if value is None:
            raise ValueError("El campo no admite null.")
        return value

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("Envía al menos un campo para actualizar.")
        return self


class CargoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str = Field(max_length=100)
    descripcion: str | None
    activo: bool
    creado_en: datetime
