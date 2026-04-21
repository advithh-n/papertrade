from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.repositories.portfolio_repo import SQLAlchemyPortfolioRepository
from app.infrastructure.market_data.yfinance_adapter import YFinanceAdapter
from app.infrastructure.auth.dependencies import get_current_user
from app.application.queries.get_portfolio import GetPortfolioQuery, GetPortfolioHandler
from app.domain.models import User

router = APIRouter()


@router.get("/")
async def get_portfolio(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    repo = SQLAlchemyPortfolioRepository(db)
    handler = GetPortfolioHandler(repo, YFinanceAdapter())
    result = await handler.handle(GetPortfolioQuery(user_id=user.id))
    if not result:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    return result


@router.get("/performance")
async def get_performance(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    repo = SQLAlchemyPortfolioRepository(db)
    handler = GetPortfolioHandler(repo, YFinanceAdapter())
    result = await handler.handle(GetPortfolioQuery(user_id=user.id))
    if not result:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    return {
        "total_value": result["total_value"],
        "total_return": result["total_return"],
        "total_return_pct": result["total_return_pct"],
        "cash_balance": result["cash_balance"],
        "invested": result["total_market_value"],
        "realized_pnl": result["realized_pnl"],
    }
