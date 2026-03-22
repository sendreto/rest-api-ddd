import pytest
from unittest.mock import AsyncMock
from app.presentation.api.deps import *
from app.infrastructure.repositories.user_repository_impl import SQLAlchemyUserRepository
from app.infrastructure.repositories.catalog_repository_impl import SQLAlchemyCategoryRepository, SQLAlchemyMovieRepository
from app.application.use_cases.user_use_cases import *
from app.application.use_cases.category_use_cases import *
from app.application.use_cases.movie_use_cases import *

@pytest.mark.asyncio
async def test_all_deps():
    db = AsyncMock()
    
    assert isinstance(get_user_repository(db), SQLAlchemyUserRepository)
    assert isinstance(get_category_repository(db), SQLAlchemyCategoryRepository)
    assert isinstance(get_movie_repository(db), SQLAlchemyMovieRepository)
    
    user_repo = get_user_repository(db)
    cat_repo = get_category_repository(db)
    mov_repo = get_movie_repository(db)
    
    assert isinstance(get_register_user_use_case(user_repo), RegisterUserUseCase)
    assert isinstance(get_login_user_use_case(user_repo), LoginUserUseCase)
    assert isinstance(get_delete_my_account_use_case(user_repo), DeleteMyAccountUseCase)
    
    assert isinstance(get_create_category_use_case(cat_repo), CreateCategoryUseCase)
    assert isinstance(get_get_category_use_case(cat_repo), GetCategoryUseCase)
    assert isinstance(get_list_categories_use_case(cat_repo), ListCategoriesUseCase)
    assert isinstance(get_update_category_use_case(cat_repo), UpdateCategoryUseCase)
    assert isinstance(get_delete_category_use_case(cat_repo), DeleteCategoryUseCase)
    
    assert isinstance(get_create_movie_use_case(mov_repo, cat_repo), CreateMovieUseCase)
    assert isinstance(get_get_movie_use_case(mov_repo), GetMovieUseCase)
    assert isinstance(get_list_movies_use_case(mov_repo), ListMoviesUseCase)
    assert isinstance(get_update_movie_use_case(mov_repo, cat_repo), UpdateMovieUseCase)
    assert isinstance(get_delete_movie_use_case(mov_repo), DeleteMovieUseCase)
    assert isinstance(get_add_to_watchlist_use_case(mov_repo), AddMovieToWatchlistUseCase)
