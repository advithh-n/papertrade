"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { api } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { BookOpen, ChevronRight } from "lucide-react";

export default function LearnPage() {
  const { data } = useQuery({ queryKey: ["modules"], queryFn: api.getModules });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Learning Center</h1>
        <p className="text-muted-foreground">Master stock market fundamentals through interactive lessons and quizzes.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {data?.modules?.map((m: any) => (
          <Link key={m.module} href={`/learn/${encodeURIComponent(m.module)}`}>
            <Card className="hover:border-primary/50 transition-colors cursor-pointer h-full">
              <CardContent className="p-6">
                <BookOpen className="h-8 w-8 text-primary mb-3" />
                <h3 className="font-bold text-lg mb-1">{m.module}</h3>
                <div className="flex items-center justify-between mt-4">
                  <Badge variant="secondary">{m.lesson_count} lessons</Badge>
                  <ChevronRight className="h-4 w-4 text-muted-foreground" />
                </div>
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>
    </div>
  );
}
