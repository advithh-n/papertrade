from __future__ import annotations
from dataclasses import dataclass
from uuid import UUID
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass
class GetDailyChallengesQuery:
    user_id: UUID
    date: datetime | None = None


class GetDailyChallengesHandler:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def handle(self, query: GetDailyChallengesQuery) -> dict:
        from app.infrastructure.persistence.models import DailyChallengeModel, UserDailyChallengeModel
        target_date = query.date or datetime.utcnow()
        date_start = target_date.replace(hour=0, minute=0, second=0, microsecond=0)

        result = await self.db.execute(
            select(DailyChallengeModel).where(DailyChallengeModel.date >= date_start).limit(3)
        )
        challenges = result.scalars().all()

        # Get user progress
        challenge_ids = [c.id for c in challenges]
        progress_result = await self.db.execute(
            select(UserDailyChallengeModel).where(
                UserDailyChallengeModel.user_id == query.user_id,
                UserDailyChallengeModel.challenge_id.in_(challenge_ids),
            )
        )
        progress_map = {p.challenge_id: p for p in progress_result.scalars().all()}

        items = []
        for c in challenges:
            p = progress_map.get(c.id)
            items.append({
                "id": str(c.id),
                "difficulty": c.difficulty,
                "challenge_type": c.challenge_type,
                "title": c.title,
                "description": c.description,
                "target_value": c.target_value,
                "xp_reward": c.xp_reward,
                "progress": p.progress if p else 0,
                "completed": p.completed if p else False,
            })

        return {"date": date_start.isoformat(), "challenges": items}
