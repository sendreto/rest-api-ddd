from typing import Protocol, Optional, List
from app.domain.entities.catalog import Category, Movie

class CategoryRepository(Protocol):
    async def get_all(self) -> List[Category]:
        ...

    async def get_by_id(self, category_id: int) -> Optional[Category]:
        ...
        
    async def get_by_ids(self, category_ids: List[int]) -> List[Category]:
        ...

    async def create(self, category: Category) -> Category:
        ...

    async def update(self, category: Category) -> Category:
        ...

    async def delete(self, category: Category) -> None:
        ...

class MovieRepository(Protocol):
    async def get_all(self) -> List[Movie]:
        ...

    async def get_by_id(self, movie_id: int) -> Optional[Movie]:
        ...

    async def create(self, movie: Movie) -> Movie:
        ...

    async def update(self, movie: Movie) -> Movie:
        ...

    async def delete(self, movie: Movie) -> None:
        ...

    async def add_to_watchlist(self, user_id: int, movie_id: int) -> None:
        ...
