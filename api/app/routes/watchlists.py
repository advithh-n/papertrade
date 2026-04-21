from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from uuid import UUID, uuid4
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.models import WatchlistModel, WatchlistItemModel
from app.infrastructure.auth.dependencies import get_current_user
from app.domain.models import User

router = APIRouter()


class CreateWatchlistRequest(BaseModel):
    name: str = "My Watchlist"


class AddItemRequest(BaseModel):
    ticker: str
    exchange: str = "US"


@router.get("/")
async def get_watchlists(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(WatchlistModel).where(WatchlistModel.user_id == user.id)
    )
    watchlists = result.scalars().all()
    data = []
    for w in watchlists:
        items_result = await db.execute(
            select(WatchlistItemModel).where(WatchlistItemModel.watchlist_id == w.id)
        )
        items = [{"ticker": i.ticker, "exchange": i.exchange, "added_at": i.added_at.isoformat()}
                 for i in items_result.scalars().all()]
        data.append({"id": str(w.id), "name": w.name, "items": items, "created_at": w.created_at.isoformat()})
    return {"watchlists": data}


@router.post("/", status_code=201)
async def create_watchlist(req: CreateWatchlistRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    w = WatchlistModel(id=uuid4(), user_id=user.id, name=req.name)
    db.add(w)
    await db.commit()
    return {"id": str(w.id), "name": w.name}


@router.delete("/{watchlist_id}")
async def delete_watchlist(watchlist_id: UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(WatchlistModel).where(WatchlistModel.id == watchlist_id, WatchlistModel.user_id == user.id)
    )
    w = result.scalar_one_or_none()
    if not w:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    await db.delete(w)
    await db.commit()
    return {"deleted": True}


@router.post("/{watchlist_id}/items")
async def add_item(watchlist_id: UUID, req: AddItemRequest, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(WatchlistModel).where(WatchlistModel.id == watchlist_id, WatchlistModel.user_id == user.id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Watchlist not found")
    item = WatchlistItemModel(id=uuid4(), watchlist_id=watchlist_id, ticker=req.ticker.upper(), exchange=req.exchange)
    db.add(item)
    await db.commit()
    return {"ticker": item.ticker, "exchange": item.exchange}


@router.delete("/{watchlist_id}/items/{ticker}")
async def remove_item(watchlist_id: UUID, ticker: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await db.execute(
        delete(WatchlistItemModel).where(
            WatchlistItemModel.watchlist_id == watchlist_id,
            WatchlistItemModel.ticker == ticker.upper(),
        )
    )
    await db.commit()
    return {"removed": True}
