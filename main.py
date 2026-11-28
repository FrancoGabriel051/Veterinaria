from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.database import init_db
from app.routes.cliente_routes import router as cliente_router
from app.routes.servicio_routes import router as servicio_router
from app.routes.consulta_routes import router as consulta_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Veterinaria API",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(cliente_router)
app.include_router(servicio_router)
app.include_router(consulta_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
