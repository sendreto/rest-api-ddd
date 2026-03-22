import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException
from app.presentation.api.routes.movies import create_movie, get_movie, get_all_movies, update_movie, delete_movie, add_to_watchlist
from app.domain.entities.catalog import Movie, Category
from app.application.dtos.catalog import MovieCreate, MovieUpdate
from app.domain.exceptions.base import EntityNotFoundException, MovieAlreadyInWatchlistException


@pytest.mark.asyncio
async def test_get_all_movies():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()
    mock_request = MagicMock()
    mock_request.base_url = "http://testserver/"
    mock_request.url_for.return_value = "http://testserver/dummy"

    m1 = Movie(id=1, title="Test", description="Desc", release_year=2020)
    mock_use_case.execute.return_value = [m1]

    response = await get_all_movies(mock_request, mock_user, mock_use_case)
    assert len(response) == 1
    assert len(response[0].links) == 3


@pytest.mark.asyncio
async def test_create_movie_success():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()

    m_create = MovieCreate(title="Test", description="Desc", release_year=2020, category_ids=[1])
    mock_use_case.execute.return_value = Movie(id=1, title="Test", description="Desc", release_year=2020)
    
    response = await create_movie(m_create, mock_user, mock_use_case)
    assert response.title == "Test"
    mock_use_case.execute.assert_called_once_with(
        title="Test", description="Desc", release_year=2020, category_ids=[1]
    )


@pytest.mark.asyncio
async def test_create_movie_invalid_category():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()
    
    mock_use_case.execute.side_effect = EntityNotFoundException("Category not found")

    m_create = MovieCreate(title="Test", description="Desc", release_year=2020, category_ids=[1, 2])

    with pytest.raises(HTTPException) as exc:
        await create_movie(m_create, mock_user, mock_use_case)
    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_get_movie_success():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()
    mock_request = MagicMock()
    mock_request.url = "http://testserver/dummy"
    mock_request.url_for.return_value = "http://testserver/dummy"

    m1 = Movie(id=1, title="Test")
    mock_use_case.execute.return_value = m1

    response = await get_movie(1, mock_request, mock_user, mock_use_case)
    assert response.title == "Test"


@pytest.mark.asyncio
async def test_get_movie_not_found():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()
    mock_request = MagicMock()
    
    mock_use_case.execute.side_effect = EntityNotFoundException()

    with pytest.raises(HTTPException):
        await get_movie(99, mock_request, mock_user, mock_use_case)


@pytest.mark.asyncio
async def test_update_movie_success():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()

    m1_updated = Movie(id=1, title="New")
    mock_use_case.execute.return_value = m1_updated

    m_update = MovieUpdate(title="New", category_ids=[2])
    response = await update_movie(1, m_update, mock_user, mock_use_case)

    assert response.title == "New"
    mock_use_case.execute.assert_called_once_with(
        movie_id=1, title="New", description=None, release_year=None, category_ids=[2]
    )


@pytest.mark.asyncio
async def test_update_movie_invalid_category():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()
    
    mock_use_case.execute.side_effect = EntityNotFoundException("categories not found")

    m_update = MovieUpdate(title="New", category_ids=[2])

    with pytest.raises(HTTPException):
        await update_movie(1, m_update, mock_user, mock_use_case)


@pytest.mark.asyncio
async def test_update_movie_not_found():
    mock_use_case = AsyncMock()
    mock_use_case.execute.side_effect = EntityNotFoundException()

    with pytest.raises(HTTPException):
        await update_movie(99, MovieUpdate(title="X"), MagicMock(), mock_use_case)


@pytest.mark.asyncio
async def test_delete_movie_success():
    mock_use_case = AsyncMock()
    response = await delete_movie(1, MagicMock(), mock_use_case)
    mock_use_case.execute.assert_called_once_with(1)


@pytest.mark.asyncio
async def test_delete_movie_not_found():
    mock_use_case = AsyncMock()
    mock_use_case.execute.side_effect = EntityNotFoundException()

    with pytest.raises(HTTPException):
        await delete_movie(99, MagicMock(), mock_use_case)


@pytest.mark.asyncio
async def test_add_to_watchlist_success():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()
    mock_user.id = 1

    response = await add_to_watchlist(1, mock_user, mock_use_case)
    assert "adicionado" in response["message"].lower()


@pytest.mark.asyncio
async def test_add_to_watchlist_duplicate():
    mock_use_case = AsyncMock()
    mock_user = MagicMock()
    mock_user.id = 1

    mock_use_case.execute.side_effect = MovieAlreadyInWatchlistException()

    with pytest.raises(HTTPException) as exc:
        await add_to_watchlist(1, mock_user, mock_use_case)
    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_add_to_watchlist_not_found():
    mock_use_case = AsyncMock()
    mock_use_case.execute.side_effect = EntityNotFoundException()

    with pytest.raises(HTTPException):
        await add_to_watchlist(99, MagicMock(), mock_use_case)
