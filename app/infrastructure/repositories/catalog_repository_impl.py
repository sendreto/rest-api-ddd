from typing import Optional, List
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert

from app.domain.entities.catalog import Category as DomainCategory, Movie as DomainMovie
from app.domain.repositories.catalog_repository import CategoryRepository, MovieRepository
from app.infrastructure.orm.catalog import Category as ORMCategory, Movie as ORMMovie, user_watchlist_table

class SQLAlchemyCategoryRepository(CategoryRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, orm_category: ORMCategory) -> DomainCategory:
        return DomainCategory(
            id=orm_category.id,
            name=orm_category.name
        )

    def _to_orm(self, domain_category: DomainCategory) -> ORMCategory:
        return ORMCategory(
            id=domain_category.id,
            name=domain_category.name
        )

    async def get_all(self) -> List[DomainCategory]:
        result = await self.session.execute(select(ORMCategory))
        orm_categories = result.scalars().all()
        return [self._to_domain(c) for c in orm_categories]

    async def get_by_id(self, category_id: int) -> Optional[DomainCategory]:
        result = await self.session.execute(select(ORMCategory).where(ORMCategory.id == category_id))
        orm_category = result.scalars().first()
        return self._to_domain(orm_category) if orm_category else None

    async def get_by_ids(self, category_ids: List[int]) -> List[DomainCategory]:
        result = await self.session.execute(select(ORMCategory).where(ORMCategory.id.in_(category_ids)))
        orm_categories = result.scalars().all()
        return [self._to_domain(c) for c in orm_categories]

    async def create(self, category: DomainCategory) -> DomainCategory:
        orm_category = self._to_orm(category)
        self.session.add(orm_category)
        await self.session.commit()
        await self.session.refresh(orm_category)
        return self._to_domain(orm_category)

    async def update(self, category: DomainCategory) -> DomainCategory:
        result = await self.session.execute(select(ORMCategory).where(ORMCategory.id == category.id))
        orm_category = result.scalars().first()
        if orm_category:
            orm_category.name = category.name
            await self.session.commit()
            await self.session.refresh(orm_category)
            return self._to_domain(orm_category)
        raise ValueError("Categoria não encontrada")

    async def delete(self, category: DomainCategory) -> None:
        result = await self.session.execute(select(ORMCategory).where(ORMCategory.id == category.id))
        orm_category = result.scalars().first()
        if orm_category:
            await self.session.delete(orm_category)
            await self.session.commit()


class SQLAlchemyMovieRepository(MovieRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, orm_movie: ORMMovie) -> DomainMovie:
        return DomainMovie(
            id=orm_movie.id,
            title=orm_movie.title,
            description=orm_movie.description,
            release_year=orm_movie.release_year,
            categories=[DomainCategory(id=c.id, name=c.name) for c in orm_movie.categories]
        )

    def _to_orm(self, domain_movie: DomainMovie) -> ORMMovie:
        orm_movie = ORMMovie(
            id=domain_movie.id,
            title=domain_movie.title,
            description=domain_movie.description,
            release_year=domain_movie.release_year
        )
        # Assuming category objects are mapped beforehand or in the UC depending on business rules, 
        # actual mapping happens here or in UC.
        return orm_movie

    async def get_all(self) -> List[DomainMovie]:
        result = await self.session.execute(select(ORMMovie))
        orm_movies = result.scalars().all()
        return [self._to_domain(m) for m in orm_movies]

    async def get_by_id(self, movie_id: int) -> Optional[DomainMovie]:
        result = await self.session.execute(select(ORMMovie).where(ORMMovie.id == movie_id))
        orm_movie = result.scalars().first()
        return self._to_domain(orm_movie) if orm_movie else None

    async def create(self, movie: DomainMovie) -> DomainMovie:
        orm_movie = self._to_orm(movie)
        if movie.categories:
             category_ids = [c.id for c in movie.categories if c.id is not None]
             if category_ids:
                 result = await self.session.execute(select(ORMCategory).where(ORMCategory.id.in_(category_ids)))
                 orm_movie.categories = result.scalars().all()
                 
        self.session.add(orm_movie)
        await self.session.commit()
        await self.session.refresh(orm_movie)
        return self._to_domain(orm_movie)

    async def update(self, movie: DomainMovie) -> DomainMovie:
        result = await self.session.execute(select(ORMMovie).where(ORMMovie.id == movie.id))
        orm_movie = result.scalars().first()
        if orm_movie:
            orm_movie.title = movie.title
            orm_movie.description = movie.description
            orm_movie.release_year = movie.release_year
            
            # Atualizar categorias se a lista foi explicitamente fornecida
            if movie.categories:
                category_ids = [c.id for c in movie.categories if c.id is not None]
                cat_result = await self.session.execute(select(ORMCategory).where(ORMCategory.id.in_(category_ids)))
                orm_movie.categories = cat_result.scalars().all()
            
            await self.session.commit()
            await self.session.refresh(orm_movie)
            return self._to_domain(orm_movie)
        raise ValueError("Filme não encontrado")

    async def delete(self, movie: DomainMovie) -> None:
        result = await self.session.execute(select(ORMMovie).where(ORMMovie.id == movie.id))
        orm_movie = result.scalars().first()
        if orm_movie:
            await self.session.delete(orm_movie)
            await self.session.commit()

    async def add_to_watchlist(self, user_id: int, movie_id: int) -> None:
        await self.session.execute(insert(user_watchlist_table).values(user_id=user_id, movie_id=movie_id))
        await self.session.commit()
