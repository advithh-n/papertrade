from fastapi import APIRouter, Depends
from app.infrastructure.auth.dependencies import get_current_user
from app.domain.models import User

router = APIRouter()


@router.get("/me")
async def get_profile(user: User = Depends(get_current_user)):
    return {
        "id": str(user.id), "email": user.email, "username": user.username,
        "display_name": user.display_name, "xp": user.xp, "level": user.level,
        "level_name": user.level_name, "level_progress": user.level_progress,
        "xp_for_next_level": user.xp_for_next_level, "streak_days": user.streak_days,
        "created_at": user.created_at.isoformat(),
    }
