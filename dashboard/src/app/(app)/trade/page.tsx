"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { api } from "@/lib/api";
import { Input } from "@/components/ui/input";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { formatCurrency, formatPercent, cn } from "@/lib/utils";
import { Search } from "lucide-react";

export default function TradePage() {
  const [query, setQuery] = useState("");

  const { data: trending } = useQuery({
    queryKey: ["trending"],
    queryFn: api.getTrending,
  });

  const { data: searchResults } = useQuery({
    queryKey: ["search", query],
    queryFn: () => api.searchStocks(query),
    enabled: query.length >= 1,
  });

  return (
    <div className="space-y-6">
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
        <Input
          placeholder="Search stocks (e.g., AAPL, BHP.AX, TSLA)"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="pl-10"
        />
      </div>

      {query && searchResults?.results?.length > 0 && (
        <Card>
          <CardHeader><CardTitle>Search Results</CardTitle></CardHeader>
          <CardContent>
            <div className="space-y-2">
              {searchResults.results.map((r: any) => (
                <Link
                  key={r.ticker}
                  href={`/trade/${r.ticker}`}
                  className="flex items-center justify-between p-3 rounded-md hover:bg-secondary transition-colors"
                >
                  <div>
                    <span className="font-mono font-bold text-primary">{r.ticker}</span>
                    <span className="text-sm text-muted-foreground ml-2">{r.name}</span>
                  </div>
                  <span className="text-xs text-muted-foreground">{r.exchange}</span>
                </Link>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader><CardTitle>Trending Stocks</CardTitle></CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            {trending?.trending?.map((stock: any) => {
              const changePct = parseFloat(stock.change_pct);
              return (
                <Link
                  key={stock.ticker}
                  href={`/trade/${stock.ticker}`}
                  className="flex items-center justify-between p-3 rounded-md border border-border hover:bg-secondary transition-colors"
                >
                  <div>
                    <span className="font-mono font-bold">{stock.ticker}</span>
                    <p className="text-xs text-muted-foreground truncate max-w-[200px]">{stock.name}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-mono text-sm">{formatCurrency(stock.price)}</p>
                    <p className={cn("text-xs font-mono", changePct >= 0 ? "text-green" : "text-red")}>
                      {formatPercent(changePct)}
                    </p>
                  </div>
                </Link>
              );
            })}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
