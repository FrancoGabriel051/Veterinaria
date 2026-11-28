from pydantic import BaseModel, Field
from typing import Optional


class ClienteBase(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=150)
    dni: str = Field(..., min_length=1, max_length=20)
    telefono: Optional[str] = Field(None, max_length=50)
    email: Optional[str] = Field(None, max_length=150)
    mascota_nombre: Optional[str] = Field(None, max_length=100)
    mascota_especie: Optional[str] = Field(None, max_length=100)
    estado: str = Field(default="ACTIVO", max_length=20)


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(ClienteBase):
    pass


class ClienteResponse(ClienteBase):
    id: int

    class Config:
        from_attributes = True
