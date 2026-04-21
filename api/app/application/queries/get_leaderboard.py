from __future__ import annotations
from dataclasses import dataclass


@dataclass
class GetLeaderboardQuery:
    board_type: str = "portfolio_return"  # portfolio_return | xp | trades
    period: str = "all_time"  # daily | weekly | monthly | all_time
    limit: int = 50


class GetLeaderboardHandler:
    def __init__(self, leaderboard_cache, user_repo):
        self.leaderboard_cache = leaderboard_cache
        self.user_repo = user_repo

    async def handle(self, query: GetLeaderboardQuery) -> dict:
        from app.infrastructure.cache.leaderboard import get_top
        entries = await get_top(query.board_type, query.period, query.limit)

        # Enrich with user info
        enriched = []
        for entry in entries:
            user = await self.user_repo.get_by_id(entry["user_id"])
            if user:
                enriched.append({
                    **entry,
                    "username": user.username,
                    "display_name": user.display_name,
                    "level": user.level,
                    "level_name": user.level_name,
                })

        return {
            "board_type": query.board_type,
            "period": query.period,
            "entries": enriched,
        }
