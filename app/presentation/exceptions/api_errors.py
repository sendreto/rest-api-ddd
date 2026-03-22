from fastapi import status
from typing import TypedDict


class ErrorDict(TypedDict, total=False):
    status_code: int
    detail: str
    headers: dict[str, str]


class AuthErrors:
    USER_ALREADY_EXISTS: ErrorDict = {
        "status_code": status.HTTP_400_BAD_REQUEST,
        "detail": "Username já está registado"
    }

    INVALID_CREDENTIALS: ErrorDict = {
        "status_code": status.HTTP_401_UNAUTHORIZED,
        "detail": "Credenciais inválidas",
        "headers": {"WWW-Authenticate": "Bearer"},
    }


class MovieErrors:
    NOT_FOUND: ErrorDict = {
        "status_code": status.HTTP_404_NOT_FOUND,
        "detail": "Filme não encontrado"
    }


class CategoryErrors:
    NOT_FOUND: ErrorDict = {
        "status_code": status.HTTP_404_NOT_FOUND,
        "detail": "Categoria não encontrada"
    }
