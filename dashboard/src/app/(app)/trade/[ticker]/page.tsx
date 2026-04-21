"use client";

import { use } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { StockChart } from "@/components/trading/stock-chart";
import { TradeForm } from "@/components/trading/trade-form";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { formatCurrency, formatPercent, cn } from "@/lib/utils";

export default function StockDetailPage({ params }: { params: Promise<{ ticker: string }> }) {
  const { ticker } = use(params);

  const { data: quote, isLoading: quoteLoading } = useQuery({
    queryKey: ["quote", ticker],
    queryFn: () => api.getQuote(ticker),
    refetchInterval: 60000,
  });

  const { data: history, isLoading: historyLoading } = useQuery({
    queryKey: ["history", ticker],
    queryFn: () => api.getHistory(ticker, "3mo", "1d"),
  });

  if (quoteLoading) {
    return <Skeleton className="h-[600px]" />;
  }

  if (!quote) {
    return <div className="text-center py-16 text-muted-foreground">Stock not found: {ticker}</div>;
  }

  const changePct = parseFloat(quote.change_pct);
  const isPositive = changePct >= 0;

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <div className="lg:col-span-2 space-y-6">
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle className="text-2xl font-mono">{ticker}</CardTitle>
                <p className="text-sm text-muted-foreground">{quote.name}</p>
              </div>
              <div className="text-right">
                <p className="text-3xl font-bold font-mono">{formatCurrency(quote.price)}</p>
                <p className={cn("text-sm font-mono", isPositive ? "text-green" : "text-red")}>
                  {isPositive ? "+" : ""}{formatCurrency(quote.change)} ({formatPercent(changePct)})
                </p>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            {historyLoading ? (
              <Skeleton className="h-[400px]" />
            ) : history ? (
              <StockChart data={history} />
            ) : null}
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle>Stock Details</CardTitle></CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {[
                { label: "Open", value: formatCurrency(quote.open) },
                { label: "High", value: formatCurrency(quote.high) },
                { label: "Low", value: formatCurrency(quote.low) },
                { label: "Prev Close", value: formatCurrency(quote.previous_close) },
                { label: "Volume", value: parseInt(quote.volume).toLocaleString() },
                { label: "Market Cap", value: quote.market_cap ? formatCurrency(parseFloat(quote.market_cap)) : "N/A" },
                { label: "Currency", value: quote.currency },
                { label: "Exchange", value: quote.exchange },
              ].map((item) => (
                <div key={item.label}>
                  <p className="text-xs text-muted-foreground">{item.label}</p>
                  <p className="text-sm font-mono font-medium">{item.value}</p>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      <div>
        <TradeForm ticker={ticker} currentPrice={quote.price} exchange={quote.exchange === "ASX" ? "ASX" : "US"} />
      </div>
    </div>
  );
}
