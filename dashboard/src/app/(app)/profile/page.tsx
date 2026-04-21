"use client";

import { useAuthStore } from "@/stores/auth";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";

export default function ProfilePage() {
  const user = useAuthStore((s) => s.user);
  if (!user) return null;

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <Card>
        <CardContent className="p-6">
          <div className="flex items-center gap-4">
            <div className="h-16 w-16 rounded-full bg-primary/20 flex items-center justify-center text-2xl font-bold text-primary">
              {user.display_name?.[0]?.toUpperCase() || user.username[0].toUpperCase()}
            </div>
            <div>
              <h1 className="text-2xl font-bold">{user.display_name || user.username}</h1>
              <p className="text-muted-foreground">@{user.username}</p>
              <Badge className="mt-1">Level {user.level} — {user.level_name}</Badge>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Progress</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          <div>
            <div className="flex justify-between text-sm mb-1">
              <span className="text-muted-foreground">XP Progress</span>
              <span>{user.xp} XP</span>
            </div>
            <Progress value={user.level_progress * 100} />
            <p className="text-xs text-muted-foreground mt-1">{user.xp_for_next_level} XP to next level</p>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div className="rounded-md bg-secondary p-3">
              <p className="text-2xl font-bold">{user.streak_days}</p>
              <p className="text-xs text-muted-foreground">Day Streak</p>
            </div>
            <div className="rounded-md bg-secondary p-3">
              <p className="text-2xl font-bold">{user.level}</p>
              <p className="text-xs text-muted-foreground">Level</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
