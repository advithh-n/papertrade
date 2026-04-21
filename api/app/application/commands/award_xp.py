from __future__ import annotations
from dataclasses import dataclass
from uuid import UUID
from app.domain.events import XPAwarded, LevelUp, AchievementUnlocked
from app.domain.models import UserAchievement


@dataclass
class AwardXPCommand:
    user_id: UUID
    amount: int
    source: str  # "trade" | "lesson" | "quiz" | "challenge" | "streak" | "achievement"
    details: str = ""


class AwardXPHandler:
    def __init__(self, user_repo, achievement_repo, event_bus, daily_cap: int = 800):
        self.user_repo = user_repo
        self.achievement_repo = achievement_repo
        self.event_bus = event_bus
        self.daily_cap = daily_cap

    async def handle(self, cmd: AwardXPCommand) -> dict:
        user = await self.user_repo.get_by_id(cmd.user_id)
        if not user:
            return {"error": "User not found"}

        old_level = user.level
        earned, leveled_up = user.add_xp(cmd.amount, self.daily_cap)

        if earned <= 0:
            return {"earned": 0, "daily_cap_reached": True}

        await self.user_repo.update(user)

        # Publish XP event
        await self.event_bus.publish("XPAwarded", {
            "user_id": str(user.id), "amount": earned, "source": cmd.source,
            "total_xp": user.xp, "level": user.level,
        })

        result = {
            "earned": earned,
            "total_xp": user.xp,
            "level": user.level,
            "level_name": user.level_name,
            "daily_cap_reached": user.xp_earned_today >= self.daily_cap,
        }

        if leveled_up:
            await self.event_bus.publish("LevelUp", {
                "user_id": str(user.id), "old_level": old_level,
                "new_level": user.level, "level_name": user.level_name,
            })
            result["leveled_up"] = True
            result["new_level_name"] = user.level_name

        # Check achievements
        achievements = await self.achievement_repo.get_all()
        for ach in achievements:
            if await self.achievement_repo.is_unlocked(user.id, ach.id):
                continue
            value = self._get_achievement_value(ach.requirement_type, user)
            if value is not None and ach.check_unlocked(value):
                ua = UserAchievement(user_id=user.id, achievement_id=ach.id)
                await self.achievement_repo.unlock(ua)
                await self.event_bus.publish("AchievementUnlocked", {
                    "user_id": str(user.id), "achievement_key": ach.key,
                    "achievement_name": ach.name, "xp_reward": ach.xp_reward,
                })

        return result

    def _get_achievement_value(self, req_type: str, user) -> int | None:
        mapping = {
            "total_xp": user.xp,
            "level": user.level,
            "streak_days": user.streak_days,
        }
        return mapping.get(req_type)
