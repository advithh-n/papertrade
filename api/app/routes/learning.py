from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.repositories.lesson_repo import SQLAlchemyLessonRepository
from app.infrastructure.persistence.repositories.user_repo import SQLAlchemyUserRepository
from app.infrastructure.persistence.repositories.achievement_repo import SQLAlchemyAchievementRepository
from app.infrastructure.events.event_bus import RedisEventBus
from app.infrastructure.auth.dependencies import get_current_user
from app.application.commands.award_xp import AwardXPHandler
from app.application.commands.complete_lesson import CompleteLessonCommand, CompleteLessonHandler
from app.application.commands.submit_quiz import SubmitQuizCommand, SubmitQuizHandler
from app.application.queries.get_lessons import GetLessonsQuery, GetLessonsHandler
from app.domain.models import User

router = APIRouter()


@router.get("/modules")
async def get_modules(db: AsyncSession = Depends(get_db)):
    repo = SQLAlchemyLessonRepository(db)
    return await GetLessonsHandler(repo).handle(GetLessonsQuery())


@router.get("/modules/{module}")
async def get_module_lessons(module: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    repo = SQLAlchemyLessonRepository(db)
    return await GetLessonsHandler(repo).handle(GetLessonsQuery(module=module, user_id=user.id))


@router.get("/lessons/{lesson_id}")
async def get_lesson(lesson_id: UUID, db: AsyncSession = Depends(get_db)):
    repo = SQLAlchemyLessonRepository(db)
    lesson = await repo.get_lesson(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.post("/lessons/{lesson_id}/complete")
async def complete_lesson(lesson_id: UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    lesson_repo = SQLAlchemyLessonRepository(db)
    user_repo = SQLAlchemyUserRepository(db)
    achievement_repo = SQLAlchemyAchievementRepository(db)
    event_bus = RedisEventBus()
    xp_handler = AwardXPHandler(user_repo, achievement_repo, event_bus)
    handler = CompleteLessonHandler(lesson_repo, xp_handler)
    result = await handler.handle(CompleteLessonCommand(user_id=user.id, lesson_id=lesson_id))
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


class QuizSubmission(BaseModel):
    answers: list[int]


@router.post("/lessons/{lesson_id}/quiz")
async def submit_quiz(lesson_id: UUID, req: QuizSubmission, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    lesson_repo = SQLAlchemyLessonRepository(db)
    user_repo = SQLAlchemyUserRepository(db)
    achievement_repo = SQLAlchemyAchievementRepository(db)
    event_bus = RedisEventBus()
    xp_handler = AwardXPHandler(user_repo, achievement_repo, event_bus)
    handler = SubmitQuizHandler(lesson_repo, xp_handler)
    return await handler.handle(SubmitQuizCommand(user_id=user.id, lesson_id=lesson_id, answers=req.answers))


@router.get("/quiz/{lesson_id}")
async def get_quiz(lesson_id: UUID, db: AsyncSession = Depends(get_db)):
    repo = SQLAlchemyLessonRepository(db)
    questions = await repo.get_quiz_questions(lesson_id)
    # Remove correct_index for client
    safe = [{"id": q["id"], "question": q["question"], "options": q["options"]} for q in questions]
    return {"questions": safe}


@router.get("/glossary")
async def get_glossary(category: str | None = None, db: AsyncSession = Depends(get_db)):
    repo = SQLAlchemyLessonRepository(db)
    terms = await repo.get_glossary(category)
    return {"terms": terms}
