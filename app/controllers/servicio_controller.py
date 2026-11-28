import sqlite3
from fastapi import HTTPException, status

from app.models.servicio import ServicioModel
from app.views import ServicioCreate, ServicioUpdate


class ServicioController:

    @staticmethod
    def list_servicios(conn: sqlite3.Connection):
        rows = ServicioModel.get_all(conn)
        return [dict(row) for row in rows]

    @staticmethod
    def get_servicio(conn: sqlite3.Connection, servicio_id: int):
        row = ServicioModel.get_by_id(conn, servicio_id)
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Servicio con ID {servicio_id} no encontrado."
            )
        return dict(row)

    @staticmethod
    def search_by_nombre(conn: sqlite3.Connection, nombre: str):
        """Pauta Desafío B — búsqueda parcial LIKE %nombre%."""
        rows = ServicioModel.search_by_nombre(conn, nombre)
        return [dict(row) for row in rows]

    @staticmethod
    def create_servicio(conn: sqlite3.Connection, data: ServicioCreate):
        new_id = ServicioModel.create(conn, data.nombre, data.descripcion, data.precio, data.stock)
        return {**data.model_dump(), "id": new_id}

    @staticmethod
    def update_servicio(conn: sqlite3.Connection, servicio_id: int, data: ServicioUpdate):
        updated = ServicioModel.update(
            conn, servicio_id, data.nombre, data.descripcion, data.precio, data.stock
        )
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Servicio con ID {servicio_id} no encontrado."
            )
        return {**data.model_dump(), "id": servicio_id}

    @staticmethod
    def delete_servicio(conn: sqlite3.Connection, servicio_id: int):
        deleted = ServicioModel.delete(conn, servicio_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Servicio con ID {servicio_id} no encontrado."
            )
        return {"detail": "Servicio eliminado exitosamente"}
