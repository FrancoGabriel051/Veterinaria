import sqlite3

from app.models.consulta import ConsultaModel
from app.views import ConsultaCreate


class ConsultaController:

    @staticmethod
    def list_consultas(conn: sqlite3.Connection):
        return ConsultaModel.get_all(conn)

    @staticmethod
    def create_consulta(conn: sqlite3.Connection, data: ConsultaCreate):
        items_dicts = [i.model_dump() for i in data.items]
        consulta_id = ConsultaModel.create_transaction(
            conn, data.cliente_id, items_dicts, data.observaciones or ""
        )
        return {"message": "Consulta registrada exitosamente", "consulta_id": consulta_id}
