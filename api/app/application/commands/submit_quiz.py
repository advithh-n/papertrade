from __future__ import annotations
from dataclasses import dataclass
from uuid import UUID


@dataclass
class SubmitQuizCommand:
    user_id: UUID
    lesson_id: UUID
    answers: list[int]  # list of selected option indices


class SubmitQuizHandler:
    def __init__(self, lesson_repo, xp_handler):
        self.lesson_repo = lesson_repo
        self.xp_handler = xp_handler

    async def handle(self, cmd: SubmitQuizCommand) -> dict:
        questions = await self.lesson_repo.get_quiz_questions(cmd.lesson_id)
        if not questions:
            return {"error": "No quiz found for this lesson"}

        correct = 0
        total = len(questions)
        results = []
        for i, q in enumerate(questions):
            answer = cmd.answers[i] if i < len(cmd.answers) else -1
            is_correct = answer == q["correct_index"]
            if is_correct:
                correct += 1
            results.append({
                "question": q["question"],
                "your_answer": answer,
                "correct_answer": q["correct_index"],
                "correct": is_correct,
                "explanation": q.get("explanation", ""),
            })

        score = correct / total if total > 0 else 0
        await self.lesson_repo.mark_complete(cmd.user_id, cmd.lesson_id, score=score)

        xp_result = {}
        if score >= 0.6:
            from app.application.commands.award_xp import AwardXPCommand
            xp_result = await self.xp_handler.handle(AwardXPCommand(
                user_id=cmd.user_id, amount=75, source="quiz",
                details=f"Quiz score: {score:.0%}",
            ))

        return {
            "score": score,
            "correct": correct,
            "total": total,
            "passed": score >= 0.6,
            "results": results,
            "xp": xp_result,
        }
