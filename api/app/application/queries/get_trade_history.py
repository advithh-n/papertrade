from __future__ import annotations
from dataclasses import dataclass
from uuid import UUID


@dataclass
class GetTradeHistoryQuery:
    user_id: UUID
    limit: int = 50
    offset: int = 0


class GetTradeHistoryHandler:
    def __init__(self, trade_repo):
        self.trade_repo = trade_repo

    async def handle(self, query: GetTradeHistoryQuery) -> dict:
        trades = await self.trade_repo.get_by_user(query.user_id, query.limit, query.offset)
        total = await self.trade_repo.count_by_user(query.user_id)
        return {
            "trades": list(trades),
            "total": total,
            "limit": query.limit,
            "offset": query.offset,
        }
