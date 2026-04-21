"use client";

import { use } from "react";
import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { api } from "@/lib/api";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Check, Clock, Star } from "lucide-react";

export default function ModulePage({ params }: { params: Promise<{ module: string }> }) {
  const { module } = use(params);
  const decodedModule = decodeURIComponent(module);

  const { data } = useQuery({
    queryKey: ["lessons", decodedModule],
    queryFn: () => api.getModuleLessons(decodedModule),
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">{decodedModule}</h1>
        <p className="text-muted-foreground">{data?.lessons?.length || 0} lessons</p>
      </div>

      <div className="space-y-3">
        {data?.lessons?.map((lesson: any, i: number) => (
          <Link key={lesson.id} href={`/learn/${module}/${lesson.id}`}>
            <Card className="hover:border-primary/50 transition-colors cursor-pointer">
              <CardContent className="p-4 flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="flex h-8 w-8 items-center justify-center rounded-full bg-secondary text-sm font-bold">
                    {lesson.completed ? <Check className="h-4 w-4 text-green" /> : i + 1}
                  </div>
                  <div>
                    <h3 className="font-medium">{lesson.title}</h3>
                    <div className="flex items-center gap-2 mt-1">
                      <Badge variant="outline" className="text-xs">{lesson.difficulty}</Badge>
                      <span className="text-xs text-muted-foreground flex items-center gap-1">
                        <Clock className="h-3 w-3" />{lesson.estimated_minutes} min
                      </span>
                      <span className="text-xs text-muted-foreground flex items-center gap-1">
                        <Star className="h-3 w-3" />{lesson.xp_reward} XP
                      </span>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>
    </div>
  );
}
