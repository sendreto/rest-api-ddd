import os
import pytest
from unittest.mock import AsyncMock

# Set testing environment variable before importing main/app
os.environ["TESTING"] = "1"


@pytest.fixture(autouse=True)
def mock_db_session():
    """Provides a global mock for DB session if needed"""
    session = AsyncMock()
    return session
