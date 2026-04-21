from __future__ import annotations
from dataclasses import dataclass, field
from decimal import Decimal
from uuid import UUID, uuid4
from .trading import DomainEvent


@dataclass(frozen=True)
class XPAwarded(DomainEvent):
    user_id: UUID = field(default_factory=uuid4)
    amount: int = 0
    source: str = ""
    details: str = ""


@dataclass(frozen=True)
class LevelUp(DomainEvent):
    user_id: UUID = field(default_factory=uuid4)
    old_level: int = 0
    new_level: int = 0
    level_name: str = ""


@dataclass(frozen=True)
class AchievementUnlocked(DomainEvent):
    user_id: UUID = field(default_factory=uuid4)
    achievement_key: str = ""
    achievement_name: str = ""
    xp_reward: int = 0


@dataclass(frozen=True)
class StreakUpdated(DomainEvent):
    user_id: UUID = field(default_factory=uuid4)
    streak_days: int = 0
    bonus_xp: int = 0
