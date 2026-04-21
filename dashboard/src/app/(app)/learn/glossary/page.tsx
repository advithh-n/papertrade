"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Search } from "lucide-react";

export default function GlossaryPage() {
  const [search, setSearch] = useState("");
  const { data } = useQuery({ queryKey: ["glossary"], queryFn: () => api.getGlossary() });

  const terms = (data?.terms || []).filter((t: any) =>
    t.term.toLowerCase().includes(search.toLowerCase()) ||
    t.definition.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Glossary</h1>
        <p className="text-muted-foreground">Stock market terms and definitions</p>
      </div>

      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
        <Input placeholder="Search terms..." value={search} onChange={(e) => setSearch(e.target.value)} className="pl-10" />
      </div>

      <div className="space-y-3">
        {terms.map((t: any) => (
          <Card key={t.id}>
            <CardContent className="p-4">
              <div className="flex items-start justify-between">
                <h3 className="font-bold text-primary">{t.term}</h3>
                <Badge variant="outline" className="text-xs">{t.category}</Badge>
              </div>
              <p className="text-sm text-muted-foreground mt-1">{t.definition}</p>
              {t.related_terms && (
                <div className="flex gap-1 mt-2">
                  {JSON.parse(t.related_terms).map((r: string) => (
                    <Badge key={r} variant="secondary" className="text-xs">{r}</Badge>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
