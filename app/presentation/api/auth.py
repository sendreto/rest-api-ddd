from fastapi import APIRouter, HTTPException, Depends
from typing import Annotated

from app.presentation.exceptions.api_errors import AuthErrors
from app.application.dtos.user import UserCreate, UserResponse
from app.application.dtos.health import Message
from app.presentation.api.deps import CurrentUser, OAuth2FormDep
from app.domain.exceptions.base import UserAlreadyExistsException, InvalidCredentialsException

# Use Cases mapped
from app.application.use_cases.user_use_cases import RegisterUserUseCase, LoginUserUseCase, DeleteMyAccountUseCase
from app.presentation.api.deps import get_register_user_use_case, get_login_user_use_case, get_delete_my_account_use_case

router = APIRouter()

@router.post(
    "/register",
    response_model=UserResponse,
    summary="Registar novo utilizador",
    responses={AuthErrors.USER_ALREADY_EXISTS["status_code"]: {
        "description": AuthErrors.USER_ALREADY_EXISTS["detail"]}}  # type: ignore
)
async def register(
    user: UserCreate, 
    use_case: RegisterUserUseCase = Depends(get_register_user_use_case)
):
    try:
        new_user = await use_case.execute(user.username, user.password)
        return new_user
    except UserAlreadyExistsException:
        raise HTTPException(**AuthErrors.USER_ALREADY_EXISTS)

@router.post("/login", summary="Gerar token de acesso")
async def login(
    form_data: OAuth2FormDep,
    use_case: LoginUserUseCase = Depends(get_login_user_use_case)
):
    try:
        access_token = await use_case.execute(form_data.username, form_data.password)
        return {"access_token": access_token, "token_type": "bearer"}
    except InvalidCredentialsException:
        raise HTTPException(**AuthErrors.INVALID_CREDENTIALS)

@router.delete("/me", response_model=Message, summary="Remover a própria conta (HATEOAS)")
async def delete_my_account(
    current_user: CurrentUser,
    use_case: DeleteMyAccountUseCase = Depends(get_delete_my_account_use_case)
):
    """
    Remove a conta do utilizador autenticado.
    """
    await use_case.execute(current_user)
    return {"message": "A sua conta e os dados associados foram removidos com sucesso."}
