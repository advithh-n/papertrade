from __future__ import annotations
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.persistence.models import DailyChallengeModel

CHALLENGE_TEMPLATES = [
    {"difficulty": "easy", "type": "make_trade", "title": "First Trade of the Day", "desc": "Execute at least 1 trade today", "target": 1, "xp": 30},
    {"difficulty": "easy", "type": "view_stocks", "title": "Market Explorer", "desc": "View 5 different stock quotes", "target": 5, "xp": 30},
    {"difficulty": "easy", "type": "complete_lesson", "title": "Knowledge Seeker", "desc": "Complete 1 lesson today", "target": 1, "xp": 30},
    {"difficulty": "medium", "type": "profitable_trade", "title": "Green Day", "desc": "Make a profitable trade", "target": 1, "xp": 60},
    {"difficulty": "medium", "type": "diversify", "title": "Diversifier", "desc": "Hold positions in 3 different sectors", "target": 3, "xp": 60},
    {"difficulty": "medium", "type": "quiz_pass", "title": "Quiz Master", "desc": "Pass a quiz with 80%+ score", "target": 1, "xp": 60},
    {"difficulty": "hard", "type": "trade_volume", "title": "Big Mover", "desc": "Execute trades totaling $10,000+", "target": 10000, "xp": 100},
    {"difficulty": "hard", "type": "portfolio_return", "title": "Portfolio Growth", "desc": "Achieve 1%+ portfolio return today", "target": 1, "xp": 100},
    {"difficulty": "hard", "type": "complete_module", "title": "Module Master", "desc": "Complete all lessons in a module", "target": 1, "xp": 100},
]


async def generate_daily_challenges(db: AsyncSession, date: datetime | None = None) -> list[dict]:
    target_date = date or datetime.utcnow()
    date_start = target_date.replace(hour=0, minute=0, second=0, microsecond=0)

    import random
    easy = [t for t in CHALLENGE_TEMPLATES if t["difficulty"] == "easy"]
    medium = [t for t in CHALLENGE_TEMPLATES if t["difficulty"] == "medium"]
    hard = [t for t in CHALLENGE_TEMPLATES if t["difficulty"] == "hard"]

    selected = [random.choice(easy), random.choice(medium), random.choice(hard)]
    created = []

    for t in selected:
        challenge = DailyChallengeModel(
            id=uuid.uuid4(), date=date_start, difficulty=t["difficulty"],
            challenge_type=t["type"], title=t["title"],
            description=t["desc"], target_value=t["target"], xp_reward=t["xp"],
        )
        db.add(challenge)
        created.append({"id": str(challenge.id), "title": t["title"], "difficulty": t["difficulty"]})

    await db.commit()
    return created
