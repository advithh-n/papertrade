from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4


LEVEL_THRESHOLDS = [
    0, 100, 300, 600, 1000, 1500, 2200, 3000, 4000, 5200,
    6600, 8200, 10000, 12000, 14500, 17500, 21000, 25000, 30000, 36000,
]

LEVEL_NAMES = [
    "Rookie Trader", "Market Watcher", "Stock Scout", "Trade Apprentice",
    "Chart Reader", "Trend Spotter", "Market Analyst", "Portfolio Builder",
    "Risk Manager", "Swing Trader", "Day Trader", "Options Starter",
    "Sector Specialist", "Dividend Hunter", "Market Strategist",
    "Fund Manager", "Hedge Fund Analyst", "Trading Veteran",
    "Wall Street Wolf", "Legendary Investor",
]


@dataclass
class User:
    id: UUID = field(default_factory=uuid4)
    email: str = ""
    username: str = ""
    hashed_password: str = ""
    display_name: str = ""
    xp: int = 0
    level: int = 1
    streak_days: int = 0
    last_active_date: datetime | None = None
    xp_earned_today: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    is_active: bool = True

    @property
    def level_name(self) -> str:
        idx = min(self.level - 1, len(LEVEL_NAMES) - 1)
        return LEVEL_NAMES[idx]

    @property
    def xp_for_next_level(self) -> int:
        if self.level >= len(LEVEL_THRESHOLDS):
            return 0
        return LEVEL_THRESHOLDS[self.level] - self.xp

    @property
    def level_progress(self) -> float:
        if self.level >= len(LEVEL_THRESHOLDS):
            return 1.0
        current_threshold = LEVEL_THRESHOLDS[self.level - 1]
        next_threshold = LEVEL_THRESHOLDS[self.level]
        span = next_threshold - current_threshold
        if span == 0:
            return 1.0
        return (self.xp - current_threshold) / span

    def can_earn_xp(self, amount: int, daily_cap: int = 800) -> int:
        remaining = max(0, daily_cap - self.xp_earned_today)
        return min(amount, remaining)

    def add_xp(self, amount: int, daily_cap: int = 800) -> tuple[int, bool]:
        earned = self.can_earn_xp(amount, daily_cap)
        if earned <= 0:
            return 0, False
        self.xp += earned
        self.xp_earned_today += earned
        leveled_up = False
        while self.level < len(LEVEL_THRESHOLDS) and self.xp >= LEVEL_THRESHOLDS[self.level]:
            self.level += 1
            leveled_up = True
        return earned, leveled_up
