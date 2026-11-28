import sqlite3
from typing import List

from fastapi import APIRouter, Depends, status

from app.database import get_db_connection
from app.controllers.consulta_controller import ConsultaController
from app.views import ConsultaCreate, ConsultaResponse

router = APIRouter(prefix="/consultas", tags=["Consultas"])


@router.get("/", response_model=List[ConsultaResponse])
def get_consultas(db: sqlite3.Connection = Depends(get_db_connection)):
    return ConsultaController.list_consultas(db)


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_consulta(data: ConsultaCreate, db: sqlite3.Connection = Depends(get_db_connection)):
    return ConsultaController.create_consulta(db, data)
