import pytest
from app.infrastructure.db.database import get_db


@pytest.mark.asyncio
async def test_get_db():
    async for session in get_db():
        from sqlalchemy.ext.asyncio import AsyncSession
        assert isinstance(session, AsyncSession)
