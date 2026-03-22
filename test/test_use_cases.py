import pytest
from unittest.mock import AsyncMock, MagicMock
from app.application.use_cases.movie_use_cases import *
from app.application.use_cases.category_use_cases import *
from app.application.use_cases.user_use_cases import *
from app.domain.entities.catalog import Movie, Category
from app.domain.entities.user import User
from app.domain.exceptions.base import EntityNotFoundException, MovieAlreadyInWatchlistException

@pytest.mark.asyncio
async def test_movie_use_cases():
    mock_movie_repo = AsyncMock()
    mock_cat_repo = AsyncMock()
    
    # CreateMovieUseCase
    uc_create = CreateMovieUseCase(mock_movie_repo, mock_cat_repo)
    mock_movie_repo.create.return_value = Movie(id=1, title="Test")
    mock_cat_repo.get_by_ids.return_value = [Category(id=1, name="Act")]
    
    res = await uc_create.execute("Test", "Desc", 2020, [1])
    assert res.title == "Test"
    
    # Missing categories
    mock_cat_repo.get_by_ids.return_value = []
    with pytest.raises(EntityNotFoundException):
        await uc_create.execute("Test", "Desc", 2020, [1])

    # No categories
    res2 = await uc_create.execute("Test2", "Desc", 2020, None)
    assert res2.title == "Test"

    # GetMovieUseCase
    uc_get = GetMovieUseCase(mock_movie_repo)
    mock_movie_repo.get_by_id.return_value = Movie(id=1, title="Test")
    res = await uc_get.execute(1)
    assert res.title == "Test"
    
    mock_movie_repo.get_by_id.return_value = None
    with pytest.raises(EntityNotFoundException):
        await uc_get.execute(99)

    # ListMoviesUseCase
    uc_list = ListMoviesUseCase(mock_movie_repo)
    mock_movie_repo.get_all.return_value = [Movie(id=1, title="Test")]
    res = await uc_list.execute()
    assert len(res) == 1

    # UpdateMovieUseCase
    uc_update = UpdateMovieUseCase(mock_movie_repo, mock_cat_repo)
    mock_movie_repo.get_by_id.return_value = Movie(id=1, title="Old")
    mock_movie_repo.update.return_value = Movie(id=1, title="New", description="D", release_year=2021)
    mock_cat_repo.get_by_ids.return_value = [Category(id=1, name="Act")]
    res = await uc_update.execute(1, "New", "D", 2021, [1])
    assert res.title == "New"
    
    with pytest.raises(EntityNotFoundException):
        await uc_update.execute(1, "New", "D", 2021, [1, 2])
        
    mock_movie_repo.get_by_id.return_value = None
    with pytest.raises(EntityNotFoundException):
        await uc_update.execute(99)
        
    # DeleteMovieUseCase
    uc_del = DeleteMovieUseCase(mock_movie_repo)
    mock_movie_repo.get_by_id.return_value = Movie(id=1, title="T")
    await uc_del.execute(1)
    
    mock_movie_repo.get_by_id.return_value = None
    with pytest.raises(EntityNotFoundException):
        await uc_del.execute(99)
        
    # AddMovieToWatchlistUseCase
    uc_add = AddMovieToWatchlistUseCase(mock_movie_repo)
    mock_movie_repo.get_by_id.return_value = Movie(id=1, title="T")
    await uc_add.execute(1, 1)
    
    mock_movie_repo.get_by_id.return_value = None
    with pytest.raises(EntityNotFoundException):
        await uc_add.execute(1, 99)
        
    mock_movie_repo.get_by_id.return_value = Movie(id=1, title="T")
    mock_movie_repo.add_to_watchlist.side_effect = Exception("error")
    with pytest.raises(MovieAlreadyInWatchlistException):
        await uc_add.execute(1, 1)

@pytest.mark.asyncio
async def test_category_use_cases():
    mock_cat_repo = AsyncMock()
    
    uc_create = CreateCategoryUseCase(mock_cat_repo)
    mock_cat_repo.create.return_value = Category(id=1, name="Cat")
    res = await uc_create.execute("Cat")
    assert res.name == "Cat"
    
    uc_get = GetCategoryUseCase(mock_cat_repo)
    mock_cat_repo.get_by_id.return_value = Category(id=1, name="Cat")
    res = await uc_get.execute(1)
    
    mock_cat_repo.get_by_id.return_value = None
    with pytest.raises(EntityNotFoundException):
        await uc_get.execute(99)
        
    uc_list = ListCategoriesUseCase(mock_cat_repo)
    mock_cat_repo.get_all.return_value = [Category(id=1, name="Cat")]
    res = await uc_list.execute()
    assert len(res) == 1
    
    uc_update = UpdateCategoryUseCase(mock_cat_repo)
    mock_cat_repo.get_by_id.return_value = Category(id=1, name="Old")
    mock_cat_repo.update.return_value = Category(id=1, name="New")
    res = await uc_update.execute(1, "New")
    assert res.name == "New"
    
    mock_cat_repo.get_by_id.return_value = None
    with pytest.raises(EntityNotFoundException):
        await uc_update.execute(99, "N")
        
    uc_del = DeleteCategoryUseCase(mock_cat_repo)
    mock_cat_repo.get_by_id.return_value = Category(id=1, name="T")
    await uc_del.execute(1)
    
    mock_cat_repo.get_by_id.return_value = None
    with pytest.raises(EntityNotFoundException):
        await uc_del.execute(99)

@pytest.mark.asyncio
async def test_user_use_cases():
    mock_user_repo = AsyncMock()
    
    uc_create = RegisterUserUseCase(mock_user_repo)
    mock_user_repo.get_by_username.return_value = None
    mock_user_repo.create.return_value = User(id=1, username="test", hashed_password="h")
    res = await uc_create.execute("test", "pass")
    assert res.username == "test"
    
    mock_user_repo.get_by_username.return_value = User(id=1, username="test", hashed_password="h")
    with pytest.raises(Exception):
        await uc_create.execute("test", "pass")
        
    uc_login = LoginUserUseCase(mock_user_repo)
    
    # invalid login
    mock_user_repo.get_by_username.return_value = None
    with pytest.raises(Exception):
        await uc_login.execute("x", "y")
        
    # valid login
    from app.infrastructure.security.security import get_password_hash
    mock_user_repo.get_by_username.return_value = User(id=1, username="test", hashed_password=get_password_hash("pass"))
    token = await uc_login.execute("test", "pass")
    assert token is not None
        
    uc_del = DeleteMyAccountUseCase(mock_user_repo)
    await uc_del.execute(User(id=1, username="x", hashed_password="h"))
