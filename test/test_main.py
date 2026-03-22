from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
import pytest
from app.presentation.main import app, lifespan
from contextlib import asynccontextmanager


def test_read_root():
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "World", "api_version": "v1"}


@pytest.mark.asyncio
async def test_lifespan_success():
    mock_conn = AsyncMock()

    @asynccontextmanager
    async def mock_begin():
        yield mock_conn

    mock_engine = AsyncMock()
    mock_engine.begin = mock_begin

    with patch('app.presentation.main.engine', mock_engine):
        async with lifespan(app):
            mock_conn.run_sync.assert_called_once()


@pytest.mark.asyncio
async def test_lifespan_failure():
    @asynccontextmanager
    async def mock_begin_fail():
        raise Exception("Test DB Error")
        yield

    mock_engine = AsyncMock()
    mock_engine.begin = mock_begin_fail

    with patch('app.presentation.main.engine', mock_engine):
        with patch('app.presentation.main.logger.error') as mock_logger_error:
            async with lifespan(app):
                pass
            mock_logger_error.assert_called()
            args, _ = mock_logger_error.call_args
            assert "Erro ao conectar ou criar tabelas no banco: Test DB Error" in args[0]


def test_global_exception_handler():
    @app.get("/force_500_error")
    def force_500():
        raise Exception("Forced Exception")

    client = TestClient(app, raise_server_exceptions=False)
    with patch('app.presentation.main.logger.error') as mock_logger_error:
        response = client.get("/force_500_error")
        assert response.status_code == 500
        assert response.json() == {"detail": "Ocorreu um erro interno no servidor. Verifique os logs."}
        args, _ = mock_logger_error.call_args
        assert "Erro Crítico 500 na rota /force_500_error" in args[0]
