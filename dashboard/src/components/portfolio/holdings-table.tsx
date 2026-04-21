"use client";

import Link from "next/link";
import { formatCurrency, formatPercent, cn } from "@/lib/utils";

interface Holding {
  ticker: string;
  exchange: string;
  quantity: number;
  avg_cost: string;
  current_price: string;
  market_value: string;
  unrealized_pnl: string;
  unrealized_pnl_pct: string;
}

export function HoldingsTable({ holdings }: { holdings: Holding[] }) {
  if (!holdings.length) {
    return (
      <div className="text-center py-8 text-muted-foreground">
        No holdings yet. Start trading to build your portfolio!
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border text-muted-foreground">
            <th className="text-left py-3 px-2">Ticker</th>
            <th className="text-right py-3 px-2">Qty</th>
            <th className="text-right py-3 px-2">Avg Cost</th>
            <th className="text-right py-3 px-2">Price</th>
            <th className="text-right py-3 px-2">Value</th>
            <th className="text-right py-3 px-2">P&L</th>
            <th className="text-right py-3 px-2">%</th>
          </tr>
        </thead>
        <tbody>
          {holdings.map((h) => {
            const pnl = parseFloat(h.unrealized_pnl);
            const pnlPct = parseFloat(h.unrealized_pnl_pct);
            return (
              <tr key={h.ticker} className="border-b border-border/50 hover:bg-secondary/50 transition-colors">
                <td className="py-3 px-2">
                  <Link href={`/trade/${h.ticker}`} className="font-mono font-bold text-primary hover:underline">
                    {h.ticker}
                  </Link>
                </td>
                <td className="text-right py-3 px-2 font-mono">{h.quantity}</td>
                <td className="text-right py-3 px-2 font-mono">{formatCurrency(h.avg_cost)}</td>
                <td className="text-right py-3 px-2 font-mono">{formatCurrency(h.current_price)}</td>
                <td className="text-right py-3 px-2 font-mono">{formatCurrency(h.market_value)}</td>
                <td className={cn("text-right py-3 px-2 font-mono font-bold", pnl >= 0 ? "text-green" : "text-red")}>
                  {pnl >= 0 ? "+" : ""}{formatCurrency(h.unrealized_pnl)}
                </td>
                <td className={cn("text-right py-3 px-2 font-mono", pnlPct >= 0 ? "text-green" : "text-red")}>
                  {formatPercent(pnlPct)}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
