"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";

export default function ChallengesSlot() {
  const { data, isLoading } = useQuery({
    queryKey: ["challenges"],
    queryFn: api.getChallenges,
  });

  if (isLoading) return <Skeleton className="h-48" />;

  const challenges = data?.challenges || [];

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Daily Challenges</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {challenges.length === 0 ? (
          <p className="text-sm text-muted-foreground">No challenges today. Check back tomorrow!</p>
        ) : (
          challenges.map((c: any) => (
            <div key={c.id} className="space-y-1">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">{c.title}</span>
                <Badge variant={c.difficulty === "easy" ? "success" : c.difficulty === "medium" ? "warning" : "destructive"} className="text-xs">
                  {c.difficulty}
                </Badge>
              </div>
              <p className="text-xs text-muted-foreground">{c.description}</p>
              <div className="flex items-center gap-2">
                <Progress value={(c.progress / c.target_value) * 100} className="h-1.5" />
                <span className="text-xs text-muted-foreground">{c.progress}/{c.target_value}</span>
              </div>
            </div>
          ))
        )}
      </CardContent>
    </Card>
  );
}
