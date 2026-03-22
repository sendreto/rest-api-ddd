import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException
from app.presentation.api.routes.categories import (
    get_all_categories, create_category,
    get_category, update_category, delete_category
)
from app.domain.entities.catalog import Category
from app.application.dtos.catalog import CategoryCreate, CategoryUpdate
from app.domain.exceptions.base import EntityNotFoundException


@pytest.mark.asyncio
async def test_get_all_categories():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()
    mock_request = MagicMock()
    mock_request.base_url = "http://testserver/"
    mock_request.url_for.return_value = "http://testserver/dummy"

    cat1 = Category(id=1, name="Action")
    mock_use_case.execute.return_value = [cat1]

    response = await get_all_categories(mock_request, mock_user, mock_use_case)
    assert len(response) == 1
    assert response[0].name == "Action"
    assert len(response[0].links) == 3


@pytest.mark.asyncio
async def test_create_category():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()

    cat_create = CategoryCreate(name="Drama")
    # Retorna Category domain entity
    mock_use_case.execute.return_value = Category(id=2, name="Drama")
    response = await create_category(cat_create, mock_user, mock_use_case)

    assert response.name == "Drama"
    mock_use_case.execute.assert_called_once_with("Drama")


@pytest.mark.asyncio
async def test_get_category_success():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()

    cat1 = Category(id=1, name="Action")
    mock_use_case.execute.return_value = cat1

    response = await get_category(1, mock_user, mock_use_case)
    assert response.name == "Action"
    mock_use_case.execute.assert_called_once_with(1)

@pytest.mark.asyncio
async def test_get_category_not_found():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()
    mock_use_case.execute.side_effect = EntityNotFoundException()

    with pytest.raises(HTTPException) as exc:
        await get_category(99, mock_user, mock_use_case)
    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_update_category_success():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()

    cat1_updated = Category(id=1, name="Adventure")
    mock_use_case.execute.return_value = cat1_updated

    cat_update = CategoryUpdate(name="Adventure")
    response = await update_category(1, cat_update, mock_user, mock_use_case)

    assert response.name == "Adventure"
    mock_use_case.execute.assert_called_once_with(1, "Adventure")


@pytest.mark.asyncio
async def test_update_category_not_found():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()
    mock_use_case.execute.side_effect = EntityNotFoundException()

    with pytest.raises(HTTPException):
        await update_category(99, CategoryUpdate(name="Error"), mock_user, mock_use_case)


@pytest.mark.asyncio
async def test_delete_category_success():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()

    response = await delete_category(1, mock_user, mock_use_case)
    assert "removida" in response["message"].lower()
    mock_use_case.execute.assert_called_once_with(1)


@pytest.mark.asyncio
async def test_delete_category_not_found():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()
    mock_use_case.execute.side_effect = EntityNotFoundException()

    with pytest.raises(HTTPException):
        await delete_category(99, mock_user, mock_use_case)

