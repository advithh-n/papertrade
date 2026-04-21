from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.persistence.models import UserModel
from app.domain.models import User


class SQLAlchemyUserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, m: UserModel) -> User:
        return User(
            id=m.id, email=m.email, username=m.username,
            hashed_password=m.hashed_password, display_name=m.display_name,
            xp=m.xp, level=m.level, streak_days=m.streak_days,
            last_active_date=m.last_active_date, xp_earned_today=m.xp_earned_today,
            created_at=m.created_at, is_active=m.is_active,
        )

    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self.session.execute(select(UserModel).where(UserModel.id == user_id))
        m = result.scalar_one_or_none()
        return self._to_domain(m) if m else None

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.execute(select(UserModel).where(UserModel.email == email))
        m = result.scalar_one_or_none()
        return self._to_domain(m) if m else None

    async def get_by_username(self, username: str) -> User | None:
        result = await self.session.execute(select(UserModel).where(UserModel.username == username))
        m = result.scalar_one_or_none()
        return self._to_domain(m) if m else None

    async def create(self, user: User) -> User:
        m = UserModel(
            id=user.id, email=user.email, username=user.username,
            hashed_password=user.hashed_password, display_name=user.display_name,
            xp=user.xp, level=user.level, streak_days=user.streak_days,
            xp_earned_today=user.xp_earned_today, created_at=user.created_at,
            is_active=user.is_active,
        )
        self.session.add(m)
        await self.session.commit()
        await self.session.refresh(m)
        return self._to_domain(m)

    async def update(self, user: User) -> User:
        result = await self.session.execute(select(UserModel).where(UserModel.id == user.id))
        m = result.scalar_one()
        m.xp = user.xp
        m.level = user.level
        m.streak_days = user.streak_days
        m.last_active_date = user.last_active_date
        m.xp_earned_today = user.xp_earned_today
        m.display_name = user.display_name
        m.is_active = user.is_active
        await self.session.commit()
        return self._to_domain(m)
