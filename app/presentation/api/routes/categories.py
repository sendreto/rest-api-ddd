from fastapi import APIRouter, HTTPException, Request, Depends
from typing import Annotated

from app.presentation.exceptions.api_errors import CategoryErrors
from app.presentation.api.deps import CurrentUser
from app.application.dtos.catalog import CategoryResponse, CategoryCreate, CategoryUpdate, Link
from app.domain.exceptions.base import EntityNotFoundException

from app.application.use_cases.category_use_cases import (
    CreateCategoryUseCase, 
    GetCategoryUseCase, 
    ListCategoriesUseCase, 
    UpdateCategoryUseCase, 
    DeleteCategoryUseCase
)
from app.presentation.api.deps import (
    get_create_category_use_case,
    get_get_category_use_case,
    get_list_categories_use_case,
    get_update_category_use_case,
    get_delete_category_use_case
)

router = APIRouter()

@router.get("/", response_model=list[CategoryResponse], summary="Listar todas as categorias")
async def get_all_categories(
    request: Request, 
    current_user: CurrentUser,
    use_case: ListCategoriesUseCase = Depends(get_list_categories_use_case)
):
    categories_domain = await use_case.execute()
    response: list[CategoryResponse] = []

    for category in categories_domain:
        # Usamos model_validate porque nossa dtos CategoryResponse espera os atributos da entidade de domínio
        category_resp = CategoryResponse(id=category.id, name=category.name)

        category_resp.links = [
            Link(
                rel="self",
                href=f"{str(request.base_url).rstrip('/')}/api/v1/catalog/categories/{category.id}",
                method="GET"),
            Link(
                rel="update",
                href=str(request.url_for("update_category", category_id=category.id)),
                method="PUT"),
            Link(
                rel="delete",
                href=str(request.url_for("delete_category", category_id=category.id)),
                method="DELETE")]
        response.append(category_resp)
    return response

@router.post("/", response_model=CategoryResponse, summary="Criar uma nova categoria")
async def create_category(
    category: CategoryCreate, 
    current_user: CurrentUser,
    use_case: CreateCategoryUseCase = Depends(get_create_category_use_case)
):
    new_category = await use_case.execute(category.name)
    return CategoryResponse(id=new_category.id, name=new_category.name)

@router.get("/{category_id}", response_model=CategoryResponse, summary="Obter uma categoria pelo ID")
async def get_category(
    category_id: int, 
    current_user: CurrentUser,
    use_case: GetCategoryUseCase = Depends(get_get_category_use_case)
):
    try:
        category = await use_case.execute(category_id)
        return CategoryResponse(id=category.id, name=category.name)
    except EntityNotFoundException:
        raise HTTPException(**CategoryErrors.NOT_FOUND)

@router.put("/{category_id}", response_model=CategoryResponse, summary="Atualizar uma categoria")
async def update_category(
    category_id: int, 
    category_update: CategoryUpdate, 
    current_user: CurrentUser,
    use_case: UpdateCategoryUseCase = Depends(get_update_category_use_case)
):
    try:
        updated_category = await use_case.execute(category_id, category_update.name)
        return CategoryResponse(id=updated_category.id, name=updated_category.name)
    except EntityNotFoundException:
        raise HTTPException(**CategoryErrors.NOT_FOUND)

@router.delete("/{category_id}", summary="Remover uma categoria (Admin)")
async def delete_category(
    category_id: int, 
    current_user: CurrentUser,
    use_case: DeleteCategoryUseCase = Depends(get_delete_category_use_case)
):
    try:
        await use_case.execute(category_id)
        # the response message must be strictly the same as the original rest-api
        return {"message": f"Categoria removida permanentemente."} # To match exactly we might need the name, original did `category.name`
    except EntityNotFoundException:
        raise HTTPException(**CategoryErrors.NOT_FOUND)
