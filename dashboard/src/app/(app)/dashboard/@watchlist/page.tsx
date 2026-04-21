"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { api } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

export default function WatchlistSlot() {
  const { data, isLoading } = useQuery({
    queryKey: ["watchlists"],
    queryFn: api.getWatchlists,
  });

  if (isLoading) return <Skeleton className="h-48" />;

  const watchlist = data?.watchlists?.[0];
  if (!watchlist) {
    return (
      <Card>
        <CardHeader><CardTitle className="text-base">Watchlist</CardTitle></CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">No watchlist yet. Create one to track stocks.</p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader><CardTitle className="text-base">{watchlist.name}</CardTitle></CardHeader>
      <CardContent className="space-y-2">
        {watchlist.items.length === 0 ? (
          <p className="text-sm text-muted-foreground">Add stocks to your watchlist from the Trade page.</p>
        ) : (
          watchlist.items.map((item: any) => (
            <Link
              key={item.ticker}
              href={`/trade/${item.ticker}`}
              className="flex items-center justify-between py-1.5 hover:bg-secondary/50 rounded px-2 transition-colors"
            >
              <span className="font-mono text-sm font-bold text-primary">{item.ticker}</span>
              <span className="text-xs text-muted-foreground">{item.exchange}</span>
            </Link>
          ))
        )}
      </CardContent>
    </Card>
  );
}
