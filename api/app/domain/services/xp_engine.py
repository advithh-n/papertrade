from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal

XP_TRADE = 25
XP_LESSON = 50
XP_QUIZ = 75
XP_CHALLENGE_EASY = 30
XP_CHALLENGE_MEDIUM = 60
XP_CHALLENGE_HARD = 100
XP_STREAK_3 = 100
XP_STREAK_7 = 250
XP_STREAK_30 = 500
MIN_TRADE_VALUE = Decimal("100")


class XPEngine:
    def trade_xp(self, trade_value: Decimal) -> int:
        if trade_value < MIN_TRADE_VALUE:
            return 0
        return XP_TRADE

    def lesson_xp(self) -> int:
        return XP_LESSON

    def quiz_xp(self, score_pct: float) -> int:
        if score_pct < 0.6:
            return 0
        return XP_QUIZ

    def challenge_xp(self, difficulty: str) -> int:
        return {"easy": XP_CHALLENGE_EASY, "medium": XP_CHALLENGE_MEDIUM, "hard": XP_CHALLENGE_HARD}.get(difficulty, 0)

    def streak_bonus(self, streak_days: int) -> int:
        if streak_days >= 30:
            return XP_STREAK_30
        if streak_days >= 7:
            return XP_STREAK_7
        if streak_days >= 3:
            return XP_STREAK_3
        return 0
