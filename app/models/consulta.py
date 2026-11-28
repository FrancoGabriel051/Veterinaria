import sqlite3
from typing import List, Dict
from fastapi import HTTPException


class ConsultaModel:

    @staticmethod
    def create_transaction(
        conn: sqlite3.Connection,
        cliente_id: int,
        items: List[Dict],
        observaciones: str = "",
    ) -> int:
        """
        Transacción atómica que:
        1. Verifica existencia del cliente.
        2. Verifica stock de cada servicio.
        3. Crea la cabecera (consultas).
        4. Crea los detalles (consulta_detalles).
        5. Descuenta stock de cada servicio.
        Ante cualquier error aplica rollback.
        """
        cursor = conn.cursor()
        try:
            # Verificar cliente
            cursor.execute("SELECT id FROM clientes WHERE id = ?", (cliente_id,))
            if not cursor.fetchone():
                raise HTTPException(status_code=404, detail="Cliente no encontrado")

            # ── Agrupar ítems repetidos por servicio_id y acumular cantidades ──
            grouped: Dict[int, int] = {}
            for item in items:
                sid = item["servicio_id"]
                qty = item["cantidad"]
                grouped[sid] = grouped.get(sid, 0) + qty

            total = 0.0
            processed_items = []

            for servicio_id, cantidad_total in grouped.items():
                cursor.execute(
                    "SELECT id, nombre, precio, stock FROM servicios WHERE id = ?",
                    (servicio_id,)
                )
                srv = cursor.fetchone()
                if not srv:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Servicio con ID {servicio_id} no existe"
                    )
                if srv["stock"] < cantidad_total:
                    raise HTTPException(
                        status_code=400,
                        detail=(
                            f"Stock insuficiente para: {srv['nombre']} "
                            f"(disponible: {srv['stock']}, solicitado acumulado: {cantidad_total})"
                        )
                    )

                subtotal = srv["precio"] * cantidad_total
                total += subtotal
                processed_items.append({
                    "servicio_id": servicio_id,
                    "cantidad": cantidad_total,
                    "precio_unitario": srv["precio"],
                    "subtotal": subtotal,
                })

            # Cabecera
            cursor.execute(
                "INSERT INTO consultas (cliente_id, total, observaciones) VALUES (?, ?, ?)",
                (cliente_id, total, observaciones)
            )
            consulta_id = cursor.lastrowid

            # Detalles + descuento de stock (misma transacción)
            for p in processed_items:
                cursor.execute(
                    "INSERT INTO consulta_detalles "
                    "(consulta_id, servicio_id, cantidad, precio_unitario, subtotal) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (consulta_id, p["servicio_id"], p["cantidad"],
                     p["precio_unitario"], p["subtotal"])
                )
                cursor.execute(
                    "UPDATE servicios SET stock = stock - ? WHERE id = ?",
                    (p["cantidad"], p["servicio_id"])
                )

            conn.commit()
            return consulta_id

        except Exception:
            conn.rollback()
            raise

    @staticmethod
    def get_all(conn: sqlite3.Connection) -> List[dict]:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.id, c.cliente_id, cl.nombre AS cliente_nombre,
                   c.fecha, c.total, c.observaciones
            FROM consultas c
            JOIN clientes cl ON c.cliente_id = cl.id
            ORDER BY c.id DESC
        """)
        consultas = [dict(row) for row in cursor.fetchall()]

        for c in consultas:
            cursor.execute("""
                SELECT cd.id, cd.servicio_id, s.nombre AS servicio_nombre,
                       cd.cantidad, cd.precio_unitario, cd.subtotal
                FROM consulta_detalles cd
                JOIN servicios s ON cd.servicio_id = s.id
                WHERE cd.consulta_id = ?
            """, (c["id"],))
            c["items"] = [dict(d) for d in cursor.fetchall()]

        return consultas
