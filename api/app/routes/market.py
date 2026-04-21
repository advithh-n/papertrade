from fastapi import APIRouter, HTTPException, Query
from app.infrastructure.market_data.yfinance_adapter import YFinanceAdapter

router = APIRouter()
price_feed = YFinanceAdapter()


@router.get("/search")
async def search_stocks(q: str = Query(..., min_length=1)):
    results = await price_feed.search(q)
    return {"results": results}


@router.get("/quote/{ticker}")
async def get_quote(ticker: str):
    quote = await price_feed.get_quote(ticker.upper())
    if not quote:
        raise HTTPException(status_code=404, detail=f"No data for {ticker}")
    return {
        "ticker": quote.ticker, "name": quote.name, "exchange": quote.exchange,
        "price": str(quote.price), "open": str(quote.open),
        "high": str(quote.high), "low": str(quote.low),
        "previous_close": str(quote.previous_close),
        "volume": quote.volume, "change": str(quote.change),
        "change_pct": str(quote.change_pct), "currency": quote.currency,
        "market_cap": str(quote.market_cap) if quote.market_cap else None,
    }


@router.get("/history/{ticker}")
async def get_history(ticker: str, period: str = "1mo", interval: str = "1d"):
    history = await price_feed.get_history(ticker.upper(), period, interval)
    if not history:
        raise HTTPException(status_code=404, detail=f"No history for {ticker}")
    return {
        "ticker": history.ticker,
        "dates": history.dates,
        "opens": history.opens, "highs": history.highs,
        "lows": history.lows, "closes": history.closes,
        "volumes": history.volumes,
    }


TRENDING = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "BHP.AX", "CBA.AX", "CSL.AX"]


@router.get("/trending")
async def get_trending():
    results = []
    for ticker in TRENDING:
        quote = await price_feed.get_quote(ticker)
        if quote:
            results.append({
                "ticker": quote.ticker, "name": quote.name,
                "price": str(quote.price), "change_pct": str(quote.change_pct),
            })
    return {"trending": results}
