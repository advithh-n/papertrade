"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { cn } from "@/lib/utils";
import { Lock, Star } from "lucide-react";

export default function AchievementsPage() {
  const { data } = useQuery({ queryKey: ["achievements"], queryFn: api.getAchievements });

  const categories = ["trading", "learning", "streak", "milestone", "hidden"];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Achievements</h1>
        {data && (
          <div className="text-right">
            <p className="text-2xl font-bold text-primary">{data.unlocked}/{data.total}</p>
            <Progress value={(data.unlocked / data.total) * 100} className="w-32 h-2 mt-1" />
          </div>
        )}
      </div>

      {categories.map((cat) => {
        const items = data?.achievements?.filter((a: any) => a.category === cat) || [];
        if (!items.length) return null;
        return (
          <div key={cat}>
            <h2 className="text-lg font-bold capitalize mb-3">{cat}</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
              {items.map((a: any) => (
                <Card key={a.id} className={cn(!a.unlocked && "opacity-50")}>
                  <CardContent className="p-4 flex items-start gap-3">
                    <div className={cn(
                      "flex h-10 w-10 items-center justify-center rounded-full shrink-0",
                      a.unlocked ? "bg-primary/20" : "bg-secondary"
                    )}>
                      {a.unlocked ? <Star className="h-5 w-5 text-yellow-500" /> : <Lock className="h-4 w-4 text-muted-foreground" />}
                    </div>
                    <div>
                      <h3 className="font-bold text-sm">{a.name}</h3>
                      <p className="text-xs text-muted-foreground">{a.description}</p>
                      <Badge variant="secondary" className="text-xs mt-1">+{a.xp_reward} XP</Badge>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}
