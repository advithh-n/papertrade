"use client";

import { useAuthStore } from "@/stores/auth";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { Flame, Star } from "lucide-react";

export function TopBar() {
  const user = useAuthStore((s) => s.user);
  if (!user) return null;

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-border bg-card/80 backdrop-blur-sm px-6">
      <div className="flex items-center gap-4">
        <Badge variant="secondary" className="gap-1">
          <Star className="h-3 w-3 text-yellow-500" />
          Level {user.level}
        </Badge>
        <span className="text-xs text-muted-foreground">{user.level_name}</span>
      </div>

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 w-48">
          <span className="text-xs text-muted-foreground whitespace-nowrap">{user.xp} XP</span>
          <Progress value={user.level_progress * 100} className="h-2" />
          <span className="text-xs text-muted-foreground whitespace-nowrap">{user.xp_for_next_level} to go</span>
        </div>

        {user.streak_days > 0 && (
          <Badge variant="warning" className="gap-1">
            <Flame className="h-3 w-3" />
            {user.streak_days}d streak
          </Badge>
        )}

        <div className="flex items-center gap-2">
          <div className="h-8 w-8 rounded-full bg-primary/20 flex items-center justify-center text-sm font-bold text-primary">
            {user.display_name?.[0]?.toUpperCase() || user.username[0].toUpperCase()}
          </div>
          <span className="text-sm font-medium">{user.display_name || user.username}</span>
        </div>
      </div>
    </header>
  );
}
