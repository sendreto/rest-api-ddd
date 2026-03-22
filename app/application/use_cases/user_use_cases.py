from typing import Optional
from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository
from app.domain.exceptions.base import UserAlreadyExistsException, InvalidCredentialsException
from app.infrastructure.security.security import get_password_hash, verify_password, create_access_token

class RegisterUserUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def execute(self, username: str, password: str) -> User:
        existing_user = await self.user_repository.get_by_username(username)
        if existing_user:
            raise UserAlreadyExistsException(f"Usuário {username} já existe")

        hashed_password = get_password_hash(password)
        new_user = User(username=username, hashed_password=hashed_password)
        
        return await self.user_repository.create(new_user)

class LoginUserUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def execute(self, username: str, password: str) -> str:
        user = await self.user_repository.get_by_username(username)
        if not user or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsException("Usuário ou senha inválidos")
            
        return create_access_token(data={"sub": user.username})

class DeleteMyAccountUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def execute(self, user: User) -> None:
        await self.user_repository.delete(user)
