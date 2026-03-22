import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from fastapi import HTTPException
from app.presentation.api.deps import get_current_user
from app.domain.entities.user import User
import jwt

@pytest.mark.asyncio
async def test_get_current_user_success():
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_username.return_value = User(id=1, username="testuser", hashed_password="hashed_password")

    with patch('app.presentation.api.deps.jwt.decode', return_value={"sub": "testuser"}):
        user = await get_current_user("valid_token", mock_user_repo)
        assert user.username == "testuser"
        mock_user_repo.get_by_username.assert_called_once_with("testuser")

@pytest.mark.asyncio
async def test_get_current_user_invalid_payload():
    mock_user_repo = AsyncMock()

    with patch('app.presentation.api.deps.jwt.decode', return_value={}):
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user("invalid_token", mock_user_repo)
        assert exc_info.value.status_code == 401
    
    # repo mustn't be called if jwt decode fails
    mock_user_repo.get_by_username.assert_not_called()

@pytest.mark.asyncio
async def test_get_current_user_jwt_error():
    mock_user_repo = AsyncMock()

    with patch('app.presentation.api.deps.jwt.decode', side_effect=jwt.PyJWTError("JWT Error")):
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user("invalid_token", mock_user_repo)
        assert exc_info.value.status_code == 401
        
    mock_user_repo.get_by_username.assert_not_called()

@pytest.mark.asyncio
async def test_get_current_user_not_found():
    mock_user_repo = AsyncMock()
    mock_user_repo.get_by_username.return_value = None

    with patch('app.presentation.api.deps.jwt.decode', return_value={"sub": "testuser"}):
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user("valid_token", mock_user_repo)
        assert exc_info.value.status_code == 401
