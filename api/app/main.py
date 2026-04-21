from contextlib import asynccontextmanager
import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.infrastructure.persistence.database import engine
from app.infrastructure.cache.redis_client import redis_pool
from app.middleware.request_id import RequestIDMiddleware
from app.routes import auth, users, market, portfolios, trades, options, watchlists, gamification, learning, ws

log = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("starting_papertrade", environment=settings.environment)
    yield
    await engine.dispose()
    await redis_pool.aclose()
    log.info("shutdown_complete")


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(RequestIDMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(market.router, prefix="/market", tags=["market"])
app.include_router(portfolios.router, prefix="/portfolios", tags=["portfolios"])
app.include_router(trades.router, prefix="/trades", tags=["trades"])
app.include_router(options.router, prefix="/options", tags=["options"])
app.include_router(watchlists.router, prefix="/watchlists", tags=["watchlists"])
app.include_router(gamification.router, prefix="/gamification", tags=["gamification"])
app.include_router(learning.router, prefix="/learning", tags=["learning"])
app.include_router(ws.router, prefix="/ws", tags=["websocket"])


@app.get("/health")
async def health():
    return {"status": "ok", "service": settings.app_name}
