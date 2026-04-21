from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4


class AchievementCategory(str, Enum):
    TRADING = "trading"
    LEARNING = "learning"
    STREAK = "streak"
    MILESTONE = "milestone"
    HIDDEN = "hidden"


@dataclass
class Achievement:
    id: UUID = field(default_factory=uuid4)
    key: str = ""
    name: str = ""
    description: str = ""
    category: AchievementCategory = AchievementCategory.TRADING
    xp_reward: int = 0
    icon: str = ""
    requirement_type: str = ""
    requirement_value: int = 0

    def check_unlocked(self, current_value: int) -> bool:
        return current_value >= self.requirement_value


@dataclass
class UserAchievement:
    id: UUID = field(default_factory=uuid4)
    user_id: UUID = field(default_factory=uuid4)
    achievement_id: UUID = field(default_factory=uuid4)
    unlocked_at: datetime = field(default_factory=datetime.utcnow)
