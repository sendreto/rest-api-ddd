from typing import Protocol, Optional, List
from app.domain.entities.user import User

class UserRepository(Protocol):
    async def get_by_id(self, user_id: int) -> Optional[User]:
        ...

    async def get_by_username(self, username: str) -> Optional[User]:
        ...

    async def create(self, user: User) -> User:
        ...

    async def delete(self, user: User) -> None:
        ...
