from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from decimal import Decimal
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.models import OptionsTradeModel
from app.infrastructure.persistence.repositories.portfolio_repo import SQLAlchemyPortfolioRepository
from app.infrastructure.auth.dependencies import get_current_user
from app.domain.models import User

router = APIRouter()


class OptionsTradeRequest(BaseModel):
    ticker: str
    option_type: str  # "call" or "put"
    side: str  # "buy" or "sell"
    strike_price: Decimal
    expiry_date: str  # ISO format
    premium: Decimal
    contracts: int = 1


@router.post("/trade")
async def place_options_trade(
    req: OptionsTradeRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    portfolio_repo = SQLAlchemyPortfolioRepository(db)
    portfolio = await portfolio_repo.get_by_user_id(user.id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    total_cost = req.premium * req.contracts * 100  # Options are per 100 shares
    if req.side == "buy" and not portfolio.can_afford(total_cost):
        raise HTTPException(status_code=400, detail="Insufficient funds")

    trade = OptionsTradeModel(
        id=uuid4(), user_id=user.id, portfolio_id=portfolio.id,
        ticker=req.ticker.upper(), option_type=req.option_type,
        side=req.side, strike_price=req.strike_price,
        expiry_date=datetime.fromisoformat(req.expiry_date),
        premium=req.premium, contracts=req.contracts,
    )
    db.add(trade)

    if req.side == "buy":
        portfolio.debit(total_cost)
        await portfolio_repo.update(portfolio)

    await db.commit()
    return {"trade_id": str(trade.id), "status": "open", "total_cost": str(total_cost)}


@router.get("/")
async def get_options_trades(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(OptionsTradeModel).where(OptionsTradeModel.user_id == user.id)
        .order_by(OptionsTradeModel.created_at.desc())
    )
    trades = result.scalars().all()
    return {"trades": [
        {"id": str(t.id), "ticker": t.ticker, "option_type": t.option_type,
         "side": t.side, "strike_price": str(t.strike_price),
         "expiry_date": t.expiry_date.isoformat(), "premium": str(t.premium),
         "contracts": t.contracts, "status": t.status, "created_at": t.created_at.isoformat()}
        for t in trades
    ]}
