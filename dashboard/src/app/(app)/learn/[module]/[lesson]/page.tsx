"use client";

import { use, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { showXPToast } from "@/components/gamification/xp-toast";
import { toast } from "sonner";

export default function LessonPage({ params }: { params: Promise<{ module: string; lesson: string }> }) {
  const { lesson: lessonId } = use(params);
  const queryClient = useQueryClient();
  const [showQuiz, setShowQuiz] = useState(false);
  const [answers, setAnswers] = useState<number[]>([]);

  const { data: lesson } = useQuery({
    queryKey: ["lesson", lessonId],
    queryFn: () => api.getLesson(lessonId),
  });

  const { data: quiz } = useQuery({
    queryKey: ["quiz", lessonId],
    queryFn: () => api.getQuiz(lessonId),
    enabled: showQuiz,
  });

  const completeMutation = useMutation({
    mutationFn: () => api.completeLesson(lessonId),
    onSuccess: (result: any) => {
      toast.success("Lesson completed!");
      if (result?.xp?.earned) showXPToast(result.xp.earned, "Lesson completed");
      queryClient.invalidateQueries({ queryKey: ["lessons"] });
    },
  });

  const submitQuizMutation = useMutation({
    mutationFn: (ans: number[]) => api.submitQuiz(lessonId, ans),
    onSuccess: (result: any) => {
      if (result.passed) {
        toast.success(`Quiz passed! ${result.correct}/${result.total}`);
        if (result?.xp?.earned) showXPToast(result.xp.earned, "Quiz passed");
      } else {
        toast.error(`Quiz failed: ${result.correct}/${result.total}. Need 60% to pass.`);
      }
      queryClient.invalidateQueries({ queryKey: ["lessons"] });
    },
  });

  if (!lesson) return null;

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>{lesson.title}</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="prose prose-invert max-w-none text-sm leading-relaxed whitespace-pre-line">
            {lesson.content}
          </div>
          <div className="mt-6 flex gap-3">
            <Button onClick={() => completeMutation.mutate()} disabled={completeMutation.isPending}>
              {completeMutation.isPending ? "Completing..." : "Mark Complete"}
            </Button>
            <Button variant="outline" onClick={() => setShowQuiz(true)}>Take Quiz</Button>
          </div>
        </CardContent>
      </Card>

      {showQuiz && quiz?.questions?.length > 0 && (
        <Card>
          <CardHeader><CardTitle>Quiz</CardTitle></CardHeader>
          <CardContent className="space-y-6">
            {quiz.questions.map((q: any, qi: number) => (
              <div key={q.id} className="space-y-2">
                <p className="font-medium text-sm">{qi + 1}. {q.question}</p>
                <div className="space-y-1">
                  {q.options.map((opt: string, oi: number) => (
                    <button
                      key={oi}
                      onClick={() => {
                        const newAnswers = [...answers];
                        newAnswers[qi] = oi;
                        setAnswers(newAnswers);
                      }}
                      className={`w-full text-left px-3 py-2 rounded text-sm transition-colors ${
                        answers[qi] === oi ? "bg-primary/20 border border-primary" : "bg-secondary hover:bg-secondary/80"
                      }`}
                    >
                      {opt}
                    </button>
                  ))}
                </div>
              </div>
            ))}
            <Button
              onClick={() => submitQuizMutation.mutate(answers)}
              disabled={answers.length < quiz.questions.length || submitQuizMutation.isPending}
            >
              Submit Quiz
            </Button>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
