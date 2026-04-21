"use client";

import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { api } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";
import { showXPToast } from "@/components/gamification/xp-toast";
import { toast } from "sonner";

interface TradeFormProps {
  ticker: string;
  currentPrice: string;
  exchange?: string;
}

export function TradeForm({ ticker, currentPrice, exchange = "US" }: TradeFormProps) {
  const [side, setSide] = useState<"buy" | "sell">("buy");
  const [orderType, setOrderType] = useState("market");
  const [quantity, setQuantity] = useState(1);
  const [limitPrice, setLimitPrice] = useState("");
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: (data: any) => api.placeOrder(data),
    onSuccess: (result) => {
      toast.success(`Order ${result.status === "filled" ? "executed" : "placed"}`, {
        description: `${side.toUpperCase()} ${quantity} ${ticker} @ ${formatCurrency(result.price || currentPrice)}`,
      });
      if (result.xp_earned) {
        showXPToast(result.xp_earned, "Trade executed");
      }
      queryClient.invalidateQueries({ queryKey: ["portfolio"] });
      queryClient.invalidateQueries({ queryKey: ["trades"] });
    },
    onError: (error: Error) => {
      toast.error("Order failed", { description: error.message });
    },
  });

  const price = parseFloat(currentPrice);
  const total = price * quantity;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    mutation.mutate({
      ticker,
      side,
      order_type: orderType,
      quantity,
      exchange,
      limit_price: orderType === "limit" ? parseFloat(limitPrice) : undefined,
      stop_price: orderType === "stop_loss" ? parseFloat(limitPrice) : undefined,
      idempotency_key: `${ticker}-${side}-${Date.now()}`,
    });
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Place Order</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-2">
            <Button
              type="button"
              variant={side === "buy" ? "success" : "outline"}
              onClick={() => setSide("buy")}
            >
              Buy
            </Button>
            <Button
              type="button"
              variant={side === "sell" ? "destructive" : "outline"}
              onClick={() => setSide("sell")}
            >
              Sell
            </Button>
          </div>

          <div className="space-y-2">
            <label className="text-sm text-muted-foreground">Order Type</label>
            <div className="grid grid-cols-3 gap-2">
              {["market", "limit", "stop_loss"].map((type) => (
                <Button
                  key={type}
                  type="button"
                  size="sm"
                  variant={orderType === type ? "secondary" : "ghost"}
                  onClick={() => setOrderType(type)}
                >
                  {type === "stop_loss" ? "Stop Loss" : type.charAt(0).toUpperCase() + type.slice(1)}
                </Button>
              ))}
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-sm text-muted-foreground">Quantity</label>
            <Input
              type="number"
              min={1}
              value={quantity}
              onChange={(e) => setQuantity(parseInt(e.target.value) || 1)}
            />
          </div>

          {orderType !== "market" && (
            <div className="space-y-2">
              <label className="text-sm text-muted-foreground">
                {orderType === "limit" ? "Limit Price" : "Stop Price"}
              </label>
              <Input
                type="number"
                step="0.01"
                value={limitPrice}
                onChange={(e) => setLimitPrice(e.target.value)}
                placeholder={currentPrice}
              />
            </div>
          )}

          <div className="rounded-md bg-secondary p-3 space-y-1">
            <div className="flex justify-between text-sm">
              <span className="text-muted-foreground">Price</span>
              <span>{formatCurrency(currentPrice)}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-muted-foreground">Quantity</span>
              <span>{quantity}</span>
            </div>
            <div className="flex justify-between text-sm font-bold border-t border-border pt-1 mt-1">
              <span>Estimated Total</span>
              <span>{formatCurrency(total)}</span>
            </div>
          </div>

          <Button
            type="submit"
            className="w-full"
            variant={side === "buy" ? "success" : "destructive"}
            disabled={mutation.isPending}
          >
            {mutation.isPending ? "Processing..." : `${side === "buy" ? "Buy" : "Sell"} ${ticker}`}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
