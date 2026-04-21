"use client";

import { useAuthStore } from "@/stores/auth";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export default function SettingsPage() {
  const user = useAuthStore((s) => s.user);
  if (!user) return null;

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold">Settings</h1>

      <Card>
        <CardHeader><CardTitle>Account</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium">Email</label>
            <Input value={user.email} disabled />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Username</label>
            <Input value={user.username} disabled />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Display Name</label>
            <Input value={user.display_name} disabled />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>About PaperTrade</CardTitle></CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            PaperTrade is a gamified stock market learning platform. Trade ASX and US stocks
            with real prices using virtual money. Built with hexagonal architecture, event sourcing, and CQRS.
          </p>
          <p className="text-sm text-muted-foreground mt-2">Version 0.1.0</p>
        </CardContent>
      </Card>
    </div>
  );
}
