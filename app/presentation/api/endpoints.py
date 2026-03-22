from fastapi import APIRouter
from app.application.dtos.health import HealthCheck


router = APIRouter()


@router.get("/health", summary="Verificar status da API")
def get_health() -> HealthCheck:
    return HealthCheck(status="ok", version="1.0.0")
