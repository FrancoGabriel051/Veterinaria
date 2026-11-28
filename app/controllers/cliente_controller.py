import sqlite3
from fastapi import HTTPException, status

from app.models.cliente import ClienteModel
from app.views import ClienteCreate, ClienteUpdate


class ClienteController:

    @staticmethod
    def list_clientes(conn: sqlite3.Connection):
        rows = ClienteModel.get_all(conn)
        return [dict(row) for row in rows]

    @staticmethod
    def get_cliente(conn: sqlite3.Connection, cliente_id: int):
        row = ClienteModel.get_by_id(conn, cliente_id)
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cliente con ID {cliente_id} no encontrado."
            )
        return dict(row)

    @staticmethod
    def search_by_dni(conn: sqlite3.Connection, dni: str):
        """Pauta Desafío A — búsqueda por DNI."""
        row = ClienteModel.get_by_dni(conn, dni)
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No se encontró un cliente con DNI '{dni}'."
            )
        return dict(row)

    @staticmethod
    def create_cliente(conn: sqlite3.Connection, data: ClienteCreate):
        new_id = ClienteModel.create(
            conn, data.nombre, data.dni, data.telefono,
            data.email, data.mascota_nombre, data.mascota_especie, data.estado
        )
        return {**data.model_dump(), "id": new_id}

    @staticmethod
    def update_cliente(conn: sqlite3.Connection, cliente_id: int, data: ClienteUpdate):
        updated = ClienteModel.update(
            conn, cliente_id, data.nombre, data.dni, data.telefono,
            data.email, data.mascota_nombre, data.mascota_especie, data.estado
        )
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cliente con ID {cliente_id} no encontrado."
            )
        return {**data.model_dump(), "id": cliente_id}

    @staticmethod
    def delete_cliente(conn: sqlite3.Connection, cliente_id: int):
        deleted = ClienteModel.delete(conn, cliente_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cliente con ID {cliente_id} no encontrado."
            )
        return {"detail": "Cliente eliminado exitosamente"}
