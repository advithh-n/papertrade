from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.persistence.models import AchievementModel, UserAchievementModel
from app.domain.models import Achievement, UserAchievement, AchievementCategory


class SQLAlchemyAchievementRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, m: AchievementModel) -> Achievement:
        return Achievement(
            id=m.id, key=m.key, name=m.name, description=m.description,
            category=AchievementCategory(m.category), xp_reward=m.xp_reward,
            icon=m.icon, requirement_type=m.requirement_type,
            requirement_value=m.requirement_value,
        )

    async def get_all(self) -> list[Achievement]:
        result = await self.session.execute(select(AchievementModel))
        return [self._to_domain(m) for m in result.scalars().all()]

    async def get_user_achievements(self, user_id: UUID) -> list[UserAchievement]:
        result = await self.session.execute(
            select(UserAchievementModel).where(UserAchievementModel.user_id == user_id)
        )
        return [
            UserAchievement(id=m.id, user_id=m.user_id, achievement_id=m.achievement_id, unlocked_at=m.unlocked_at)
            for m in result.scalars().all()
        ]

    async def unlock(self, ua: UserAchievement) -> None:
        m = UserAchievementModel(
            id=ua.id, user_id=ua.user_id, achievement_id=ua.achievement_id, unlocked_at=ua.unlocked_at,
        )
        self.session.add(m)
        await self.session.commit()

    async def is_unlocked(self, user_id: UUID, achievement_id: UUID) -> bool:
        result = await self.session.execute(
            select(UserAchievementModel).where(
                UserAchievementModel.user_id == user_id,
                UserAchievementModel.achievement_id == achievement_id,
            )
        )
        return result.scalar_one_or_none() is not None
