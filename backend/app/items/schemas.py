"""Esquemas Pydantic de entrada y salida de `items`."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.tipos import Texto, TextoVisible


class ItemCreate(BaseModel):
    """Cuerpo de POST /api/items."""

    name: TextoVisible = Field(min_length=1, max_length=200)
    description: Texto | None = None


class ItemUpdate(BaseModel):
    """Cuerpo de PATCH /api/items/{id}: solo se aplican los campos enviados."""

    name: TextoVisible | None = Field(default=None, min_length=1, max_length=200)
    description: Texto | None = None

    @field_validator("name")
    @classmethod
    def _name_no_puede_ser_null(cls, value: str | None) -> str:
        """`name` puede omitirse, pero si se envía no puede ser null: la columna es NOT NULL."""
        if value is None:
            raise ValueError("name no puede ser null")
        return value


class ItemRead(BaseModel):
    """Respuesta de los endpoints de `items`."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    created_at: datetime
