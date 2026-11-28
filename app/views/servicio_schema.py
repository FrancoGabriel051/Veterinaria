from pydantic import BaseModel, Field
from typing import Optional


class ServicioBase(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=150)
    descripcion: Optional[str] = Field(None, max_length=500)
    precio: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)


class ServicioCreate(ServicioBase):
    pass


class ServicioUpdate(ServicioBase):
    pass


class ServicioResponse(ServicioBase):
    id: int

    class Config:
        from_attributes = True
