from typing import List
from app.domain.entities.catalog import Category
from app.domain.repositories.catalog_repository import CategoryRepository
from app.domain.exceptions.base import EntityNotFoundException

class CreateCategoryUseCase:
    def __init__(self, category_repository: CategoryRepository):
        self.category_repository = category_repository

    async def execute(self, name: str) -> Category:
        new_category = Category(name=name)
        return await self.category_repository.create(new_category)


class GetCategoryUseCase:
    def __init__(self, category_repository: CategoryRepository):
        self.category_repository = category_repository

    async def execute(self, category_id: int) -> Category:
        category = await self.category_repository.get_by_id(category_id)
        if not category:
            raise EntityNotFoundException(f"Categoria com id {category_id} não encontrada")
        return category


class ListCategoriesUseCase:
    def __init__(self, category_repository: CategoryRepository):
        self.category_repository = category_repository

    async def execute(self) -> List[Category]:
        return await self.category_repository.get_all()


class UpdateCategoryUseCase:
    def __init__(self, category_repository: CategoryRepository):
        self.category_repository = category_repository

    async def execute(self, category_id: int, name: str) -> Category:
        category = await self.category_repository.get_by_id(category_id)
        if not category:
            raise EntityNotFoundException(f"Categoria com id {category_id} não encontrada")
            
        category.name = name
        return await self.category_repository.update(category)


class DeleteCategoryUseCase:
    def __init__(self, category_repository: CategoryRepository):
        self.category_repository = category_repository

    async def execute(self, category_id: int) -> None:
        category = await self.category_repository.get_by_id(category_id)
        if not category:
            raise EntityNotFoundException(f"Categoria com id {category_id} não encontrada")
        await self.category_repository.delete(category)
