from app.views.cliente_schema import ClienteCreate, ClienteUpdate, ClienteResponse
from app.views.servicio_schema import ServicioCreate, ServicioUpdate, ServicioResponse
from app.views.consulta_schema import (
    ConsultaDetalleCreate,
    ConsultaDetalleResponse,
    ConsultaCreate,
    ConsultaResponse,
)

__all__ = [
    "ClienteCreate", "ClienteUpdate", "ClienteResponse",
    "ServicioCreate", "ServicioUpdate", "ServicioResponse",
    "ConsultaDetalleCreate", "ConsultaDetalleResponse",
    "ConsultaCreate", "ConsultaResponse",
]
