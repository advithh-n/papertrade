from uuid import UUID
from decimal import Decimal
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.persistence.models import PortfolioModel, HoldingModel
from app.domain.models import Portfolio, Position


class SQLAlchemyPortfolioRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, m: PortfolioModel, positions: list[Position] | None = None) -> Portfolio:
        return Portfolio(
            id=m.id, user_id=m.user_id, name=m.name,
            cash_balance=m.cash_balance, initial_balance=m.initial_balance,
            realized_pnl=m.realized_pnl, created_at=m.created_at,
            positions=positions or [],
        )

    async def get_by_id(self, portfolio_id: UUID) -> Portfolio | None:
        result = await self.session.execute(select(PortfolioModel).where(PortfolioModel.id == portfolio_id))
        m = result.scalar_one_or_none()
        if not m:
            return None
        positions = await self.get_holdings(portfolio_id)
        return self._to_domain(m, list(positions))

    async def get_by_user_id(self, user_id: UUID) -> Portfolio | None:
        result = await self.session.execute(select(PortfolioModel).where(PortfolioModel.user_id == user_id))
        m = result.scalar_one_or_none()
        if not m:
            return None
        positions = await self.get_holdings(m.id)
        return self._to_domain(m, list(positions))

    async def create(self, portfolio: Portfolio) -> Portfolio:
        m = PortfolioModel(
            id=portfolio.id, user_id=portfolio.user_id, name=portfolio.name,
            cash_balance=portfolio.cash_balance, initial_balance=portfolio.initial_balance,
            realized_pnl=portfolio.realized_pnl, created_at=portfolio.created_at,
        )
        self.session.add(m)
        await self.session.commit()
        await self.session.refresh(m)
        return self._to_domain(m)

    async def update(self, portfolio: Portfolio) -> None:
        result = await self.session.execute(select(PortfolioModel).where(PortfolioModel.id == portfolio.id))
        m = result.scalar_one()
        m.cash_balance = portfolio.cash_balance
        m.realized_pnl = portfolio.realized_pnl
        m.name = portfolio.name
        await self.session.commit()

    async def get_holdings(self, portfolio_id: UUID) -> list[Position]:
        result = await self.session.execute(
            select(HoldingModel).where(HoldingModel.portfolio_id == portfolio_id)
        )
        return [
            Position(ticker=h.ticker, exchange=h.exchange, quantity=h.quantity, avg_cost=h.avg_cost)
            for h in result.scalars().all()
        ]

    async def upsert_holding(self, portfolio_id: UUID, position: Position) -> None:
        result = await self.session.execute(
            select(HoldingModel).where(
                HoldingModel.portfolio_id == portfolio_id,
                HoldingModel.ticker == position.ticker,
            )
        )
        h = result.scalar_one_or_none()
        if h:
            h.quantity = position.quantity
            h.avg_cost = position.avg_cost
        else:
            h = HoldingModel(
                portfolio_id=portfolio_id, ticker=position.ticker,
                exchange=position.exchange, quantity=position.quantity, avg_cost=position.avg_cost,
            )
            self.session.add(h)
        await self.session.commit()

    async def delete_holding(self, portfolio_id: UUID, ticker: str) -> None:
        await self.session.execute(
            delete(HoldingModel).where(
                HoldingModel.portfolio_id == portfolio_id,
                HoldingModel.ticker == ticker,
            )
        )
        await self.session.commit()
