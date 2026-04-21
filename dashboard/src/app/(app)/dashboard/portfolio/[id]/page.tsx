"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { HoldingsTable } from "@/components/portfolio/holdings-table";
import { formatCurrency, formatPercent, cn } from "@/lib/utils";

export default function PortfolioDetailPage() {
  const { data } = useQuery({ queryKey: ["portfolio"], queryFn: api.getPortfolio });

  if (!data) return null;

  const totalReturn = parseFloat(data.total_return);
  const isPositive = totalReturn >= 0;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: "Total Value", value: formatCurrency(data.total_value) },
          { label: "Cash", value: formatCurrency(data.cash_balance) },
          { label: "Invested", value: formatCurrency(data.total_market_value) },
          { label: "Total Return", value: `${isPositive ? "+" : ""}${formatCurrency(totalReturn)}`, color: isPositive ? "text-green" : "text-red" },
        ].map((s) => (
          <Card key={s.label}>
            <CardContent className="p-4">
              <p className="text-xs text-muted-foreground">{s.label}</p>
              <p className={cn("text-xl font-bold font-mono mt-1", (s as any).color)}>{s.value}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader><CardTitle>Holdings</CardTitle></CardHeader>
        <CardContent>
          <HoldingsTable holdings={data.holdings || []} />
        </CardContent>
      </Card>
    </div>
  );
}
