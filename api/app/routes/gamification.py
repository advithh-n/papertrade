from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.repositories.user_repo import SQLAlchemyUserRepository
from app.infrastructure.persistence.repositories.achievement_repo import SQLAlchemyAchievementRepository
from app.infrastructure.auth.dependencies import get_current_user
from app.application.queries.get_achievements import GetAchievementsQuery, GetAchievementsHandler
from app.application.queries.get_challenges import GetDailyChallengesQuery, GetDailyChallengesHandler
from app.application.queries.get_leaderboard import GetLeaderboardQuery, GetLeaderboardHandler
from app.domain.models import User

router = APIRouter()


@router.get("/xp")
async def get_xp(user: User = Depends(get_current_user)):
    return {
        "xp": user.xp, "level": user.level, "level_name": user.level_name,
        "level_progress": user.level_progress, "xp_for_next_level": user.xp_for_next_level,
        "streak_days": user.streak_days, "xp_earned_today": user.xp_earned_today,
    }


@router.get("/achievements")
async def get_achievements(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    handler = GetAchievementsHandler(SQLAlchemyAchievementRepository(db))
    return await handler.handle(GetAchievementsQuery(user_id=user.id))


@router.get("/challenges")
async def get_challenges(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    handler = GetDailyChallengesHandler(db)
    return await handler.handle(GetDailyChallengesQuery(user_id=user.id))


@router.get("/leaderboard")
async def get_leaderboard(
    board_type: str = "portfolio_return",
    period: str = "all_time",
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    handler = GetLeaderboardHandler(None, SQLAlchemyUserRepository(db))
    return await handler.handle(GetLeaderboardQuery(board_type=board_type, period=period, limit=limit))
