"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Plus, Trash2, X } from "lucide-react";
import { toast } from "sonner";
import Link from "next/link";

export default function WatchlistPage() {
  const [newName, setNewName] = useState("");
  const [addTicker, setAddTicker] = useState<Record<string, string>>({});
  const queryClient = useQueryClient();

  const { data } = useQuery({ queryKey: ["watchlists"], queryFn: api.getWatchlists });

  const createMutation = useMutation({
    mutationFn: (name: string) => api.createWatchlist(name),
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ["watchlists"] }); setNewName(""); },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteWatchlist(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["watchlists"] }),
  });

  const addItemMutation = useMutation({
    mutationFn: ({ id, ticker }: { id: string; ticker: string }) => api.addWatchlistItem(id, ticker),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["watchlists"] }),
    onError: (e: Error) => toast.error(e.message),
  });

  const removeItemMutation = useMutation({
    mutationFn: ({ id, ticker }: { id: string; ticker: string }) => api.removeWatchlistItem(id, ticker),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["watchlists"] }),
  });

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Watchlists</h1>

      <div className="flex gap-2">
        <Input placeholder="New watchlist name" value={newName} onChange={(e) => setNewName(e.target.value)} className="max-w-xs" />
        <Button onClick={() => createMutation.mutate(newName || "My Watchlist")} disabled={createMutation.isPending}>
          <Plus className="h-4 w-4 mr-1" /> Create
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {data?.watchlists?.map((w: any) => (
          <Card key={w.id}>
            <CardHeader className="flex-row items-center justify-between">
              <CardTitle className="text-base">{w.name}</CardTitle>
              <Button size="icon" variant="ghost" onClick={() => deleteMutation.mutate(w.id)}><Trash2 className="h-4 w-4 text-destructive" /></Button>
            </CardHeader>
            <CardContent className="space-y-2">
              {w.items.map((item: any) => (
                <div key={item.ticker} className="flex items-center justify-between py-1">
                  <Link href={`/trade/${item.ticker}`} className="font-mono text-sm font-bold text-primary hover:underline">{item.ticker}</Link>
                  <Button size="icon" variant="ghost" className="h-6 w-6" onClick={() => removeItemMutation.mutate({ id: w.id, ticker: item.ticker })}>
                    <X className="h-3 w-3" />
                  </Button>
                </div>
              ))}
              <div className="flex gap-2 pt-2">
                <Input
                  placeholder="Add ticker"
                  value={addTicker[w.id] || ""}
                  onChange={(e) => setAddTicker({ ...addTicker, [w.id]: e.target.value })}
                  className="h-8 text-xs"
                />
                <Button
                  size="sm"
                  onClick={() => { addItemMutation.mutate({ id: w.id, ticker: addTicker[w.id] }); setAddTicker({ ...addTicker, [w.id]: "" }); }}
                  disabled={!addTicker[w.id]}
                >
                  Add
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
