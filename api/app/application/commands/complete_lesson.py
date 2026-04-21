from __future__ import annotations
from dataclasses import dataclass
from uuid import UUID


@dataclass
class CompleteLessonCommand:
    user_id: UUID
    lesson_id: UUID


class CompleteLessonHandler:
    def __init__(self, lesson_repo, xp_handler):
        self.lesson_repo = lesson_repo
        self.xp_handler = xp_handler

    async def handle(self, cmd: CompleteLessonCommand) -> dict:
        lesson = await self.lesson_repo.get_lesson(cmd.lesson_id)
        if not lesson:
            return {"error": "Lesson not found"}
        await self.lesson_repo.mark_complete(cmd.user_id, cmd.lesson_id, score=None)
        from app.application.commands.award_xp import AwardXPCommand
        xp_result = await self.xp_handler.handle(AwardXPCommand(
            user_id=cmd.user_id, amount=50, source="lesson",
            details=f"Completed: {lesson['title']}",
        ))
        return {"lesson_id": str(cmd.lesson_id), "completed": True, "xp": xp_result}
