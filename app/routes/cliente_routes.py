import sqlite3
from typing import List

from fastapi import APIRouter, Depends, status

from app.database import get_db_connection
from app.controllers.cliente_controller import ClienteController
from app.views import ClienteCreate, ClienteUpdate, ClienteResponse

router = APIRouter(prefix="/clientes", tags=["Clientes"])


# IMPORTANTE: /search debe ir ANTES de /{cliente_id}
# para que FastAPI no interprete "search" como un entero.

@router.get("/search", response_model=ClienteResponse)
def search_cliente_por_dni(
    dni: str,
    db: sqlite3.Connection = Depends(get_db_connection)
):
    """Pauta Desafío A — GET /clientes/search?dni=..."""
    return ClienteController.search_by_dni(db, dni)


@router.get("/", response_model=List[ClienteResponse])
def get_clientes(db: sqlite3.Connection = Depends(get_db_connection)):
    return ClienteController.list_clientes(db)


@router.get("/{cliente_id}", response_model=ClienteResponse)
def get_cliente(cliente_id: int, db: sqlite3.Connection = Depends(get_db_connection)):
    return ClienteController.get_cliente(db, cliente_id)


@router.post("/", response_model=ClienteResponse, status_code=status.HTTP_201_CREATED)
def create_cliente(data: ClienteCreate, db: sqlite3.Connection = Depends(get_db_connection)):
    return ClienteController.create_cliente(db, data)


@router.put("/{cliente_id}", response_model=ClienteResponse)
def update_cliente(
    cliente_id: int,
    data: ClienteUpdate,
    db: sqlite3.Connection = Depends(get_db_connection)
):
    return ClienteController.update_cliente(db, cliente_id, data)


@router.delete("/{cliente_id}", status_code=status.HTTP_200_OK)
def delete_cliente(cliente_id: int, db: sqlite3.Connection = Depends(get_db_connection)):
    try:
        return ClienteController.delete_cliente(db, cliente_id)
    except Exception as e:
        import sqlite3 as _sqlite3
        from fastapi import HTTPException
        if isinstance(e, _sqlite3.IntegrityError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No se puede eliminar un cliente con consultas registradas."
            )
        raise
