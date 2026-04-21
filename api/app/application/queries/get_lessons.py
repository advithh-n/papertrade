from __future__ import annotations
from dataclasses import dataclass
from uuid import UUID


@dataclass
class GetLessonsQuery:
    module: str | None = None
    user_id: UUID | None = None


class GetLessonsHandler:
    def __init__(self, lesson_repo):
        self.lesson_repo = lesson_repo

    async def handle(self, query: GetLessonsQuery) -> dict:
        if query.module:
            lessons = await self.lesson_repo.get_lessons_by_module(query.module)
            progress = []
            if query.user_id:
                progress = await self.lesson_repo.get_user_progress(query.user_id)
            progress_map = {p["lesson_id"]: p for p in progress}
            for lesson in lessons:
                p = progress_map.get(lesson["id"])
                lesson["completed"] = p["completed"] if p else False
                lesson["quiz_score"] = p.get("quiz_score") if p else None
            return {"module": query.module, "lessons": lessons}
        else:
            modules = await self.lesson_repo.get_all_modules()
            return {"modules": modules}
