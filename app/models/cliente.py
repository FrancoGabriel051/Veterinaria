import sqlite3
from typing import List, Optional


class ClienteModel:

    @staticmethod
    def get_all(conn: sqlite3.Connection) -> List[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nombre, dni, telefono, email, mascota_nombre, mascota_especie, estado "
            "FROM clientes ORDER BY id DESC"
        )
        return cursor.fetchall()

    @staticmethod
    def get_by_id(conn: sqlite3.Connection, cliente_id: int) -> Optional[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nombre, dni, telefono, email, mascota_nombre, mascota_especie, estado "
            "FROM clientes WHERE id = ?",
            (cliente_id,)
        )
        return cursor.fetchone()

    @staticmethod
    def get_by_dni(conn: sqlite3.Connection, dni: str) -> Optional[sqlite3.Row]:
        """Búsqueda por identificador único — Pauta Desafío A."""
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nombre, dni, telefono, email, mascota_nombre, mascota_especie, estado "
            "FROM clientes WHERE dni = ?",
            (dni,)
        )
        return cursor.fetchone()

    @staticmethod
    def create(
        conn: sqlite3.Connection,
        nombre: str,
        dni: str,
        telefono: Optional[str],
        email: Optional[str],
        mascota_nombre: Optional[str],
        mascota_especie: Optional[str],
        estado: str = "ACTIVO",
    ) -> int:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO clientes (nombre, dni, telefono, email, mascota_nombre, mascota_especie, estado) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (nombre, dni, telefono, email, mascota_nombre, mascota_especie, estado)
        )
        conn.commit()
        return cursor.lastrowid

    @staticmethod
    def update(
        conn: sqlite3.Connection,
        cliente_id: int,
        nombre: str,
        dni: str,
        telefono: Optional[str],
        email: Optional[str],
        mascota_nombre: Optional[str],
        mascota_especie: Optional[str],
        estado: str = "ACTIVO",
    ) -> bool:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE clientes SET nombre = ?, dni = ?, telefono = ?, email = ?, "
            "mascota_nombre = ?, mascota_especie = ?, estado = ? WHERE id = ?",
            (nombre, dni, telefono, email, mascota_nombre, mascota_especie, estado, cliente_id)
        )
        conn.commit()
        return cursor.rowcount > 0

    @staticmethod
    def delete(conn: sqlite3.Connection, cliente_id: int) -> bool:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
        conn.commit()
        return cursor.rowcount > 0
