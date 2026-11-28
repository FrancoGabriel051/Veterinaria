import sqlite3
from typing import Generator

DB_NAME = "veterinaria.db"


def get_db_connection() -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        # Entidad Primaria A — Clientes (identificador unívoco: DNI)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre          TEXT    NOT NULL,
                dni             TEXT    NOT NULL UNIQUE,
                telefono        TEXT,
                email           TEXT,
                mascota_nombre  TEXT,
                mascota_especie TEXT,
                estado          TEXT    NOT NULL DEFAULT 'ACTIVO'
            )
        """)

        # Migración: agregar columna estado a tablas clientes creadas previamente
        try:
            cursor.execute("ALTER TABLE clientes ADD COLUMN estado TEXT NOT NULL DEFAULT 'ACTIVO'")
        except sqlite3.OperationalError:
            # La columna ya existe; no hay que hacer nada
            pass

        # Entidad Primaria B — Servicios/Productos (con stock)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS servicios (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre      TEXT    NOT NULL,
                descripcion TEXT,
                precio      REAL    NOT NULL,
                stock       INTEGER NOT NULL DEFAULT 0
            )
        """)

        # Cabecera Transaccional — Consulta
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS consultas (
                id            INTEGER   PRIMARY KEY AUTOINCREMENT,
                cliente_id    INTEGER   NOT NULL,
                fecha         TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total         REAL      NOT NULL DEFAULT 0.0,
                observaciones TEXT,
                FOREIGN KEY (cliente_id) REFERENCES clientes (id) ON DELETE RESTRICT
            )
        """)

        # Detalle Transaccional — Ítem de consulta
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS consulta_detalles (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                consulta_id     INTEGER NOT NULL,
                servicio_id     INTEGER NOT NULL,
                cantidad        INTEGER NOT NULL,
                precio_unitario REAL    NOT NULL,
                subtotal        REAL    NOT NULL,
                FOREIGN KEY (consulta_id) REFERENCES consultas (id) ON DELETE CASCADE,
                FOREIGN KEY (servicio_id) REFERENCES servicios (id) ON DELETE RESTRICT
            )
        """)

        conn.commit()
