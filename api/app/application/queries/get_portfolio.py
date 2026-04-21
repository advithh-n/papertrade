from __future__ import annotations
from dataclasses import dataclass
from uuid import UUID


@dataclass
class GetPortfolioQuery:
    user_id: UUID
    portfolio_id: UUID | None = None


class GetPortfolioHandler:
    def __init__(self, portfolio_repo, price_feed):
        self.portfolio_repo = portfolio_repo
        self.price_feed = price_feed

    async def handle(self, query: GetPortfolioQuery) -> dict | None:
        if query.portfolio_id:
            portfolio = await self.portfolio_repo.get_by_id(query.portfolio_id)
        else:
            portfolio = await self.portfolio_repo.get_by_user_id(query.user_id)
        if not portfolio:
            return None

        # Enrich positions with current prices
        holdings = []
        for pos in portfolio.positions:
            quote = await self.price_feed.get_quote(pos.ticker)
            if quote:
                pos.current_price = quote.price
            holdings.append({
                "ticker": pos.ticker,
                "exchange": pos.exchange,
                "quantity": pos.quantity,
                "avg_cost": str(pos.avg_cost),
                "current_price": str(pos.current_price),
                "market_value": str(pos.market_value),
                "cost_basis": str(pos.cost_basis),
                "unrealized_pnl": str(pos.unrealized_pnl),
                "unrealized_pnl_pct": str(pos.unrealized_pnl_pct),
            })

        return {
            "id": str(portfolio.id),
            "name": portfolio.name,
            "cash_balance": str(portfolio.cash_balance),
            "initial_balance": str(portfolio.initial_balance),
            "total_market_value": str(portfolio.total_market_value),
            "total_value": str(portfolio.total_value),
            "total_return": str(portfolio.total_return),
            "total_return_pct": str(portfolio.total_return_pct),
            "realized_pnl": str(portfolio.realized_pnl),
            "holdings": holdings,
        }
