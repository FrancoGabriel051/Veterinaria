import sqlite3
from typing import List

from fastapi import APIRouter, Depends, status

from app.database import get_db_connection
from app.controllers.servicio_controller import ServicioController
from app.views import ServicioCreate, ServicioUpdate, ServicioResponse

router = APIRouter(prefix="/servicios", tags=["Servicios"])


# IMPORTANTE: /search debe ir ANTES de /{servicio_id}

@router.get("/search", response_model=List[ServicioResponse])
def search_servicios_por_nombre(
    nombre: str,
    db: sqlite3.Connection = Depends(get_db_connection)
):
    """Pauta Desafío B — GET /servicios/search?nombre=..."""
    return ServicioController.search_by_nombre(db, nombre)


@router.get("/", response_model=List[ServicioResponse])
def get_servicios(db: sqlite3.Connection = Depends(get_db_connection)):
    return ServicioController.list_servicios(db)


@router.get("/{servicio_id}", response_model=ServicioResponse)
def get_servicio(servicio_id: int, db: sqlite3.Connection = Depends(get_db_connection)):
    return ServicioController.get_servicio(db, servicio_id)


@router.post("/", response_model=ServicioResponse, status_code=status.HTTP_201_CREATED)
def create_servicio(data: ServicioCreate, db: sqlite3.Connection = Depends(get_db_connection)):
    return ServicioController.create_servicio(db, data)


@router.put("/{servicio_id}", response_model=ServicioResponse)
def update_servicio(
    servicio_id: int,
    data: ServicioUpdate,
    db: sqlite3.Connection = Depends(get_db_connection)
):
    return ServicioController.update_servicio(db, servicio_id, data)


@router.delete("/{servicio_id}", status_code=status.HTTP_200_OK)
def delete_servicio(servicio_id: int, db: sqlite3.Connection = Depends(get_db_connection)):
    try:
        return ServicioController.delete_servicio(db, servicio_id)
    except Exception as e:
        import sqlite3 as _sqlite3
        from fastapi import HTTPException
        if isinstance(e, _sqlite3.IntegrityError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No se puede eliminar un servicio con detalles de consulta asociados."
            )
        raise
