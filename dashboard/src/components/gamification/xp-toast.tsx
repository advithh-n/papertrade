"use client";

import { toast } from "sonner";
import { Star, Trophy, Flame, ArrowUp } from "lucide-react";

export function showXPToast(amount: number, source: string) {
  toast.success(`+${amount} XP`, {
    description: source,
    icon: <Star className="h-4 w-4 text-yellow-500" />,
    duration: 3000,
  });
}

export function showLevelUpToast(level: number, levelName: string) {
  toast.success(`Level Up! Level ${level}`, {
    description: levelName,
    icon: <ArrowUp className="h-4 w-4 text-primary" />,
    duration: 5000,
  });
}

export function showAchievementToast(name: string, xpReward: number) {
  toast.success(`Achievement Unlocked: ${name}`, {
    description: `+${xpReward} XP`,
    icon: <Trophy className="h-4 w-4 text-yellow-500" />,
    duration: 5000,
  });
}

export function showStreakToast(days: number) {
  toast.success(`${days}-Day Streak!`, {
    description: "Keep it going!",
    icon: <Flame className="h-4 w-4 text-orange-500" />,
    duration: 3000,
  });
}
