import sqlite3
from typing import List, Optional


class ServicioModel:

    @staticmethod
    def get_all(conn: sqlite3.Connection) -> List[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nombre, descripcion, precio, stock FROM servicios ORDER BY id DESC"
        )
        return cursor.fetchall()

    @staticmethod
    def get_by_id(conn: sqlite3.Connection, servicio_id: int) -> Optional[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nombre, descripcion, precio, stock FROM servicios WHERE id = ?",
            (servicio_id,)
        )
        return cursor.fetchone()

    @staticmethod
    def search_by_nombre(conn: sqlite3.Connection, nombre: str) -> List[sqlite3.Row]:
        """Búsqueda parcial con LIKE — Pauta Desafío B."""
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nombre, descripcion, precio, stock FROM servicios "
            "WHERE nombre LIKE ?",
            (f"%{nombre}%",)
        )
        return cursor.fetchall()

    @staticmethod
    def create(
        conn: sqlite3.Connection,
        nombre: str,
        descripcion: Optional[str],
        precio: float,
        stock: int,
    ) -> int:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO servicios (nombre, descripcion, precio, stock) VALUES (?, ?, ?, ?)",
            (nombre, descripcion, precio, stock)
        )
        conn.commit()
        return cursor.lastrowid

    @staticmethod
    def update(
        conn: sqlite3.Connection,
        servicio_id: int,
        nombre: str,
        descripcion: Optional[str],
        precio: float,
        stock: int,
    ) -> bool:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE servicios SET nombre = ?, descripcion = ?, precio = ?, stock = ? "
            "WHERE id = ?",
            (nombre, descripcion, precio, stock, servicio_id)
        )
        conn.commit()
        return cursor.rowcount > 0

    @staticmethod
    def delete(conn: sqlite3.Connection, servicio_id: int) -> bool:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM servicios WHERE id = ?", (servicio_id,))
        conn.commit()
        return cursor.rowcount > 0
