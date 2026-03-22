from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
import jwt

from app.infrastructure.db.database import get_db
from app.infrastructure.config import settings

# Repositories
from app.infrastructure.repositories.user_repository_impl import SQLAlchemyUserRepository
from app.infrastructure.repositories.catalog_repository_impl import SQLAlchemyCategoryRepository, SQLAlchemyMovieRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.repositories.catalog_repository import CategoryRepository, MovieRepository

# Use Cases
from app.application.use_cases.user_use_cases import RegisterUserUseCase, LoginUserUseCase, DeleteMyAccountUseCase
from app.application.use_cases.category_use_cases import CreateCategoryUseCase, GetCategoryUseCase, ListCategoriesUseCase, UpdateCategoryUseCase, DeleteCategoryUseCase
from app.application.use_cases.movie_use_cases import CreateMovieUseCase, GetMovieUseCase, ListMoviesUseCase, UpdateMovieUseCase, DeleteMovieUseCase, AddMovieToWatchlistUseCase
from app.domain.entities.user import User

SessionDep = Annotated[AsyncSession, Depends(get_db)]
OAuth2FormDep = Annotated[OAuth2PasswordRequestForm, Depends()]

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
TokenDep = Annotated[str, Depends(oauth2_scheme)]

# Dependency Providers for Repositories
def get_user_repository(db: SessionDep) -> UserRepository:
    return SQLAlchemyUserRepository(db)

def get_category_repository(db: SessionDep) -> CategoryRepository:
    return SQLAlchemyCategoryRepository(db)

def get_movie_repository(db: SessionDep) -> MovieRepository:
    return SQLAlchemyMovieRepository(db)

# Dependency Providers for Use Cases
def get_register_user_use_case(repo: UserRepository = Depends(get_user_repository)) -> RegisterUserUseCase:
    return RegisterUserUseCase(repo)

def get_login_user_use_case(repo: UserRepository = Depends(get_user_repository)) -> LoginUserUseCase:
    return LoginUserUseCase(repo)

def get_delete_my_account_use_case(repo: UserRepository = Depends(get_user_repository)) -> DeleteMyAccountUseCase:
    return DeleteMyAccountUseCase(repo)

def get_create_category_use_case(repo: CategoryRepository = Depends(get_category_repository)) -> CreateCategoryUseCase:
    return CreateCategoryUseCase(repo)

def get_list_categories_use_case(repo: CategoryRepository = Depends(get_category_repository)) -> ListCategoriesUseCase:
    return ListCategoriesUseCase(repo)

def get_get_category_use_case(repo: CategoryRepository = Depends(get_category_repository)) -> GetCategoryUseCase:
    return GetCategoryUseCase(repo)

def get_update_category_use_case(repo: CategoryRepository = Depends(get_category_repository)) -> UpdateCategoryUseCase:
    return UpdateCategoryUseCase(repo)

def get_delete_category_use_case(repo: CategoryRepository = Depends(get_category_repository)) -> DeleteCategoryUseCase:
    return DeleteCategoryUseCase(repo)

def get_create_movie_use_case(movie_repo: MovieRepository = Depends(get_movie_repository), cat_repo: CategoryRepository = Depends(get_category_repository)) -> CreateMovieUseCase:
    return CreateMovieUseCase(movie_repo, cat_repo)

def get_list_movies_use_case(repo: MovieRepository = Depends(get_movie_repository)) -> ListMoviesUseCase:
    return ListMoviesUseCase(repo)

def get_get_movie_use_case(repo: MovieRepository = Depends(get_movie_repository)) -> GetMovieUseCase:
    return GetMovieUseCase(repo)

def get_update_movie_use_case(movie_repo: MovieRepository = Depends(get_movie_repository), cat_repo: CategoryRepository = Depends(get_category_repository)) -> UpdateMovieUseCase:
    return UpdateMovieUseCase(movie_repo, cat_repo)

def get_delete_movie_use_case(repo: MovieRepository = Depends(get_movie_repository)) -> DeleteMovieUseCase:
    return DeleteMovieUseCase(repo)

def get_add_to_watchlist_use_case(repo: MovieRepository = Depends(get_movie_repository)) -> AddMovieToWatchlistUseCase:
    return AddMovieToWatchlistUseCase(repo)

async def get_current_user(token: TokenDep, user_repo: UserRepository = Depends(get_user_repository)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível validar as credenciais",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        username: str | None = payload.get("sub")
        if username is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception

    user = await user_repo.get_by_username(username)
    if user is None:
        raise credentials_exception

    return user

CurrentUser = Annotated[User, Depends(get_current_user)]
