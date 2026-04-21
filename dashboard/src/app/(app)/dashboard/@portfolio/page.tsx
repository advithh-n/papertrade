"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { HoldingsTable } from "@/components/portfolio/holdings-table";
import { Skeleton } from "@/components/ui/skeleton";

export default function PortfolioSlot() {
  const { data, isLoading } = useQuery({
    queryKey: ["portfolio"],
    queryFn: api.getPortfolio,
  });

  if (isLoading) return <Skeleton className="h-64" />;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Holdings</CardTitle>
      </CardHeader>
      <CardContent>
        <HoldingsTable holdings={data?.holdings || []} />
      </CardContent>
    </Card>
  );
}
