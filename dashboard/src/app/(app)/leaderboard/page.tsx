"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Trophy, Medal, Award } from "lucide-react";

const BOARDS = ["portfolio_return", "xp", "trades"];
const PERIODS = ["daily", "weekly", "monthly", "all_time"];

export default function LeaderboardPage() {
  const [board, setBoard] = useState("portfolio_return");
  const [period, setPeriod] = useState("all_time");

  const { data } = useQuery({
    queryKey: ["leaderboard", board, period],
    queryFn: () => api.getLeaderboard(board, period),
  });

  const rankIcon = (rank: number) => {
    if (rank === 1) return <Trophy className="h-5 w-5 text-yellow-500" />;
    if (rank === 2) return <Medal className="h-5 w-5 text-gray-400" />;
    if (rank === 3) return <Award className="h-5 w-5 text-amber-700" />;
    return <span className="text-sm text-muted-foreground w-5 text-center">{rank}</span>;
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Leaderboard</h1>

      <div className="flex flex-wrap gap-2">
        {BOARDS.map((b) => (
          <Button key={b} size="sm" variant={board === b ? "default" : "outline"} onClick={() => setBoard(b)}>
            {b.replace("_", " ").replace(/\b\w/g, (c) => c.toUpperCase())}
          </Button>
        ))}
      </div>

      <div className="flex flex-wrap gap-2">
        {PERIODS.map((p) => (
          <Button key={p} size="sm" variant={period === p ? "secondary" : "ghost"} onClick={() => setPeriod(p)}>
            {p.replace("_", " ").replace(/\b\w/g, (c) => c.toUpperCase())}
          </Button>
        ))}
      </div>

      <Card>
        <CardContent className="p-0">
          <div className="divide-y divide-border">
            {(data?.entries || []).map((entry: any) => (
              <div key={entry.user_id} className="flex items-center justify-between px-4 py-3">
                <div className="flex items-center gap-3">
                  {rankIcon(entry.rank)}
                  <div>
                    <p className="font-medium">{entry.display_name || entry.username}</p>
                    <Badge variant="outline" className="text-xs">Lv.{entry.level} {entry.level_name}</Badge>
                  </div>
                </div>
                <span className="font-mono font-bold">{typeof entry.score === "number" ? entry.score.toFixed(2) : entry.score}</span>
              </div>
            ))}
            {(!data?.entries || data.entries.length === 0) && (
              <div className="text-center py-8 text-muted-foreground">No entries yet. Start trading to appear here!</div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
