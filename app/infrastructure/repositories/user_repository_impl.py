from typing import Optional
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.user import User as DomainUser
from app.domain.repositories.user_repository import UserRepository
from app.infrastructure.orm.user import User as ORMUser

class SQLAlchemyUserRepository(UserRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, orm_user: ORMUser) -> DomainUser:
        return DomainUser(
            id=orm_user.id,
            username=orm_user.username,
            hashed_password=orm_user.hashed_password,
            is_active=orm_user.is_active
        )

    def _to_orm(self, domain_user: DomainUser) -> ORMUser:
        return ORMUser(
            id=domain_user.id,
            username=domain_user.username,
            hashed_password=domain_user.hashed_password,
            is_active=domain_user.is_active
        )

    async def get_by_id(self, user_id: int) -> Optional[DomainUser]:
        result = await self.session.execute(select(ORMUser).where(ORMUser.id == user_id))
        orm_user = result.scalars().first()
        if orm_user:
            return self._to_domain(orm_user)
        return None

    async def get_by_username(self, username: str) -> Optional[DomainUser]:
        result = await self.session.execute(select(ORMUser).where(ORMUser.username == username))
        orm_user = result.scalars().first()
        if orm_user:
            return self._to_domain(orm_user)
        return None

    async def create(self, user: DomainUser) -> DomainUser:
        orm_user = self._to_orm(user)
        self.session.add(orm_user)
        await self.session.commit()
        await self.session.refresh(orm_user)
        return self._to_domain(orm_user)

    async def delete(self, user: DomainUser) -> None:
        if user.id:
            result = await self.session.execute(select(ORMUser).where(ORMUser.id == user.id))
            orm_user = result.scalars().first()
            if orm_user:
                await self.session.delete(orm_user)
                await self.session.commit()
