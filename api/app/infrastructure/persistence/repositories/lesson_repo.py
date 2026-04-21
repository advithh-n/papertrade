from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.persistence.models import (
    LessonModel, QuizQuestionModel, UserLessonProgressModel, GlossaryModel
)
from datetime import datetime


class SQLAlchemyLessonRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all_modules(self) -> list[dict]:
        result = await self.session.execute(
            select(LessonModel.module, func.count(LessonModel.id))
            .group_by(LessonModel.module)
            .order_by(LessonModel.module)
        )
        return [{"module": r[0], "lesson_count": r[1]} for r in result.all()]

    async def get_lessons_by_module(self, module: str) -> list[dict]:
        result = await self.session.execute(
            select(LessonModel)
            .where(LessonModel.module == module)
            .order_by(LessonModel.order_index)
        )
        return [
            {"id": str(l.id), "module": l.module, "title": l.title, "slug": l.slug,
             "difficulty": l.difficulty, "xp_reward": l.xp_reward,
             "estimated_minutes": l.estimated_minutes, "order_index": l.order_index}
            for l in result.scalars().all()
        ]

    async def get_lesson(self, lesson_id: UUID) -> dict | None:
        result = await self.session.execute(select(LessonModel).where(LessonModel.id == lesson_id))
        l = result.scalar_one_or_none()
        if not l:
            return None
        return {
            "id": str(l.id), "module": l.module, "title": l.title, "slug": l.slug,
            "content": l.content, "difficulty": l.difficulty, "xp_reward": l.xp_reward,
            "estimated_minutes": l.estimated_minutes,
        }

    async def get_quiz_questions(self, lesson_id: UUID) -> list[dict]:
        result = await self.session.execute(
            select(QuizQuestionModel)
            .where(QuizQuestionModel.lesson_id == lesson_id)
            .order_by(QuizQuestionModel.order_index)
        )
        return [
            {"id": str(q.id), "question": q.question, "options": q.options,
             "correct_index": q.correct_index, "explanation": q.explanation}
            for q in result.scalars().all()
        ]

    async def mark_complete(self, user_id: UUID, lesson_id: UUID, score: float | None) -> None:
        result = await self.session.execute(
            select(UserLessonProgressModel).where(
                UserLessonProgressModel.user_id == user_id,
                UserLessonProgressModel.lesson_id == lesson_id,
            )
        )
        p = result.scalar_one_or_none()
        if p:
            p.completed = True
            p.quiz_score = score
            p.completed_at = datetime.utcnow()
        else:
            p = UserLessonProgressModel(
                user_id=user_id, lesson_id=lesson_id, completed=True,
                quiz_score=score, completed_at=datetime.utcnow(),
            )
            self.session.add(p)
        await self.session.commit()

    async def get_user_progress(self, user_id: UUID) -> list[dict]:
        result = await self.session.execute(
            select(UserLessonProgressModel).where(UserLessonProgressModel.user_id == user_id)
        )
        return [
            {"lesson_id": str(p.lesson_id), "completed": p.completed,
             "quiz_score": float(p.quiz_score) if p.quiz_score else None,
             "completed_at": p.completed_at.isoformat() if p.completed_at else None}
            for p in result.scalars().all()
        ]

    async def get_glossary(self, category: str | None = None) -> list[dict]:
        q = select(GlossaryModel).order_by(GlossaryModel.term)
        if category:
            q = q.where(GlossaryModel.category == category)
        result = await self.session.execute(q)
        return [
            {"id": str(g.id), "term": g.term, "definition": g.definition,
             "category": g.category, "related_terms": g.related_terms}
            for g in result.scalars().all()
        ]
