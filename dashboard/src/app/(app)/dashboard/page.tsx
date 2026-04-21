"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { formatCurrency, formatPercent } from "@/lib/utils";
import { cn } from "@/lib/utils";
import { TrendingUp, TrendingDown, DollarSign, Briefcase } from "lucide-react";

export default function DashboardPage() {
  const { data: perf, isLoading } = useQuery({
    queryKey: ["performance"],
    queryFn: api.getPerformance,
  });

  if (isLoading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <Skeleton key={i} className="h-32" />
        ))}
      </div>
    );
  }

  if (!perf) return null;

  const totalReturn = parseFloat(perf.total_return);
  const totalReturnPct = parseFloat(perf.total_return_pct);
  const isPositive = totalReturn >= 0;

  const stats = [
    { label: "Total Value", value: formatCurrency(perf.total_value), icon: DollarSign, color: "text-primary" },
    { label: "Total Return", value: `${isPositive ? "+" : ""}${formatCurrency(totalReturn)}`, icon: isPositive ? TrendingUp : TrendingDown, color: isPositive ? "text-green" : "text-red" },
    { label: "Return %", value: formatPercent(totalReturnPct), icon: isPositive ? TrendingUp : TrendingDown, color: isPositive ? "text-green" : "text-red" },
    { label: "Cash Available", value: formatCurrency(perf.cash_balance), icon: Briefcase, color: "text-muted-foreground" },
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
      {stats.map((stat) => (
        <Card key={stat.label}>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <p className="text-sm text-muted-foreground">{stat.label}</p>
              <stat.icon className={cn("h-4 w-4", stat.color)} />
            </div>
            <p className={cn("text-2xl font-bold mt-2", stat.color)}>{stat.value}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
