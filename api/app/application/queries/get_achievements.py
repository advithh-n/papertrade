from __future__ import annotations
from dataclasses import dataclass
from uuid import UUID


@dataclass
class GetAchievementsQuery:
    user_id: UUID


class GetAchievementsHandler:
    def __init__(self, achievement_repo):
        self.achievement_repo = achievement_repo

    async def handle(self, query: GetAchievementsQuery) -> dict:
        all_achievements = await self.achievement_repo.get_all()
        user_achievements = await self.achievement_repo.get_user_achievements(query.user_id)
        unlocked_ids = {ua.achievement_id for ua in user_achievements}
        unlock_map = {ua.achievement_id: ua.unlocked_at for ua in user_achievements}

        achievements = []
        for a in all_achievements:
            achievements.append({
                "id": str(a.id),
                "key": a.key,
                "name": a.name,
                "description": a.description,
                "category": a.category.value,
                "xp_reward": a.xp_reward,
                "icon": a.icon,
                "unlocked": a.id in unlocked_ids,
                "unlocked_at": unlock_map[a.id].isoformat() if a.id in unlock_map else None,
            })

        return {
            "total": len(all_achievements),
            "unlocked": len(unlocked_ids),
            "achievements": achievements,
        }
