from fastapi import APIRouter
from app.presentation.api import endpoints, auth
from app.presentation.api.routes import movies, categories

api_router_v1 = APIRouter()

api_router_v1.include_router(auth.router, prefix="/auth", tags=["Autenticação (v1)"])
api_router_v1.include_router(endpoints.router, prefix="/system", tags=["Sistema (v1)"])
api_router_v1.include_router(movies.router, prefix="/movies", tags=["Movies (v1)"])
api_router_v1.include_router(categories.router, prefix="/categories", tags=["Categories (v1)"])
