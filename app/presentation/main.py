from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.infrastructure.debugger import initialize_debugger
from app.presentation.api.api import api_router_v1
from app.infrastructure.db.database import engine, Base
from app.infrastructure.logger import logger
from prometheus_fastapi_instrumentator import Instrumentator

initialize_debugger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Iniciando a aplicação e conectando ao banco de dados...")
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            logger.info("Tabelas verificadas/criadas com sucesso!")
    except Exception as e:
        logger.error(f"Erro ao conectar ou criar tabelas no banco: {e}")

    yield
    logger.info("Encerrando a aplicação...")

app = FastAPI(title="Rest API", version="1.0.0", lifespan=lifespan)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Erro Crítico 500 na rota {request.url.path}: {repr(exc)}")

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Ocorreu um erro interno no servidor. Verifique os logs."},
    )

Instrumentator().instrument(app).expose(app)

app.include_router(api_router_v1, prefix="/api/v1")


@app.get("/")
def read_root():
    logger.debug("Acessaram a rota raiz da aplicação.")
    return {"Hello": "World", "api_version": "v1"}
