from typing import List, Optional
from app.domain.entities.catalog import Movie
from app.domain.repositories.catalog_repository import MovieRepository, CategoryRepository
from app.domain.exceptions.base import EntityNotFoundException, MovieAlreadyInWatchlistException

class CreateMovieUseCase:
    def __init__(self, movie_repository: MovieRepository, category_repository: CategoryRepository):
        self.movie_repository = movie_repository
        self.category_repository = category_repository

    async def execute(self, title: str, description: Optional[str], release_year: Optional[int], category_ids: Optional[List[int]]) -> Movie:
        categories = []
        if category_ids:
            categories = await self.category_repository.get_by_ids(category_ids)
            if len(categories) != len(category_ids):
                raise EntityNotFoundException("Uma ou mais categorias não encontradas")
                
        new_movie = Movie(
            title=title, 
            description=description, 
            release_year=release_year, 
            categories=categories
        )
        return await self.movie_repository.create(new_movie)

class GetMovieUseCase:
    def __init__(self, movie_repository: MovieRepository):
        self.movie_repository = movie_repository

    async def execute(self, movie_id: int) -> Movie:
        movie = await self.movie_repository.get_by_id(movie_id)
        if not movie:
            raise EntityNotFoundException(f"Filme com id {movie_id} não encontrado")
        return movie

class ListMoviesUseCase:
    def __init__(self, movie_repository: MovieRepository):
        self.movie_repository = movie_repository

    async def execute(self) -> List[Movie]:
        return await self.movie_repository.get_all()

class UpdateMovieUseCase:
    def __init__(self, movie_repository: MovieRepository, category_repository: CategoryRepository):
        self.movie_repository = movie_repository
        self.category_repository = category_repository

    async def execute(self, movie_id: int, title: Optional[str] = None, description: Optional[str] = None, release_year: Optional[int] = None, category_ids: Optional[List[int]] = None) -> Movie:
        movie = await self.movie_repository.get_by_id(movie_id)
        if not movie:
            raise EntityNotFoundException(f"Filme com id {movie_id} não encontrado")

        if title is not None:
             movie.title = title
        if description is not None:
             movie.description = description
        if release_year is not None:
             movie.release_year = release_year
             
        if category_ids is not None:
            categories = await self.category_repository.get_by_ids(category_ids)
            if len(categories) != len(category_ids):
                raise EntityNotFoundException("Uma ou mais categorias não encontradas")
            movie.categories = categories
            
        return await self.movie_repository.update(movie)

class DeleteMovieUseCase:
    def __init__(self, movie_repository: MovieRepository):
        self.movie_repository = movie_repository

    async def execute(self, movie_id: int) -> None:
        movie = await self.movie_repository.get_by_id(movie_id)
        if not movie:
            raise EntityNotFoundException(f"Filme com id {movie_id} não encontrado")
        await self.movie_repository.delete(movie)

class AddMovieToWatchlistUseCase:
    def __init__(self, movie_repository: MovieRepository):
        self.movie_repository = movie_repository

    async def execute(self, user_id: int, movie_id: int) -> None:
        movie = await self.movie_repository.get_by_id(movie_id)
        if not movie:
            raise EntityNotFoundException(f"Filme com id {movie_id} não encontrado")
        
        try:
            await self.movie_repository.add_to_watchlist(user_id=user_id, movie_id=movie_id)
        except Exception:
            # Em um cenário real melhor pegar a exceção de banco de dados específica (ConstraintViolation)
            raise MovieAlreadyInWatchlistException("Filme já está na lista de interesses")
