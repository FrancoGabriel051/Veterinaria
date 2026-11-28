from pydantic import BaseModel, Field
from typing import List, Optional


class ConsultaDetalleCreate(BaseModel):
    servicio_id: int = Field(..., gt=0)
    cantidad: int = Field(..., gt=0)


class ConsultaCreate(BaseModel):
    cliente_id: int = Field(..., gt=0)
    items: List[ConsultaDetalleCreate] = Field(..., min_length=1)
    observaciones: Optional[str] = Field(None, max_length=500)


class ConsultaDetalleResponse(BaseModel):
    id: int
    servicio_id: int
    servicio_nombre: str
    cantidad: int
    precio_unitario: float
    subtotal: float

    class Config:
        from_attributes = True


class ConsultaResponse(BaseModel):
    id: int
    cliente_id: int
    cliente_nombre: str
    fecha: str
    total: float
    observaciones: Optional[str] = None
    items: List[ConsultaDetalleResponse] = []

    class Config:
        from_attributes = True
