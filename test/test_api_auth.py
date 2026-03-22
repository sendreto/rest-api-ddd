import pytest
from unittest.mock import AsyncMock
from fastapi import HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from app.presentation.api.auth import register, login, delete_my_account
from app.application.dtos.user import UserCreate
from app.domain.entities.user import User
from app.domain.exceptions.base import UserAlreadyExistsException, InvalidCredentialsException

@pytest.mark.asyncio
async def test_register_success():
    mock_use_case = AsyncMock()
    user_data = UserCreate(username="newuser", password="password123")
    
    # Mocking o retorno do UseCase
    mock_use_case.execute.return_value = User(username="newuser", hashed_password="hashed_pwd", id=1)

    new_user = await register(user_data, mock_use_case)

    assert new_user.username == "newuser"
    assert new_user.id == 1
    mock_use_case.execute.assert_called_once_with("newuser", "password123")


@pytest.mark.asyncio
async def test_register_existing_user():
    mock_use_case = AsyncMock()
    mock_use_case.execute.side_effect = UserAlreadyExistsException()

    user_data = UserCreate(username="existinguser", password="password123")

    with pytest.raises(HTTPException) as exc_info:
        await register(user_data, mock_use_case)
    assert exc_info.value.status_code == 400


@pytest.mark.asyncio
async def test_login_success():
    mock_use_case = AsyncMock()
    mock_use_case.execute.return_value = "fake_token"

    form_data = OAuth2PasswordRequestForm(
        grant_type="",
        username="testuser",
        password="password123",
        scope="",
        client_id=None,
        client_secret=None
    )

    response = await login(form_data, mock_use_case)

    assert response["access_token"] == "fake_token"
    assert response["token_type"] == "bearer"
    mock_use_case.execute.assert_called_once_with("testuser", "password123")


@pytest.mark.asyncio
async def test_login_invalid_credentials():
    mock_use_case = AsyncMock()
    mock_use_case.execute.side_effect = InvalidCredentialsException()

    form_data = OAuth2PasswordRequestForm(
        grant_type="",
        username="wronguser",
        password="password123",
        scope="",
        client_id=None,
        client_secret=None
    )

    with pytest.raises(HTTPException) as exc_info:
        await login(form_data, mock_use_case)
    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_delete_my_account():
    mock_use_case = AsyncMock()
    mock_user = User(id=1, username="testuser", hashed_password="pwd")

    response = await delete_my_account(mock_user, mock_use_case)

    mock_use_case.execute.assert_called_once_with(mock_user)
    assert response == {"message": "A sua conta e os dados associados foram removidos com sucesso."}
