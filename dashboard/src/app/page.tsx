import Link from "next/link";
import { TrendingUp, BookOpen, Trophy, Shield } from "lucide-react";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border">
        <div className="container mx-auto flex h-16 items-center justify-between px-4">
          <div className="flex items-center gap-2">
            <TrendingUp className="h-6 w-6 text-primary" />
            <span className="text-xl font-bold">PaperTrade</span>
          </div>
          <div className="flex items-center gap-4">
            <Link href="/login" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Login
            </Link>
            <Link
              href="/register"
              className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:bg-primary/90 transition-colors"
            >
              Start Trading
            </Link>
          </div>
        </div>
      </header>

      <main>
        <section className="container mx-auto px-4 py-24 text-center">
          <h1 className="text-5xl font-bold tracking-tight mb-6">
            Learn to Trade with
            <span className="text-primary"> Zero Risk</span>
          </h1>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto mb-8">
            Practice stock trading with real market prices and virtual money.
            Master buy, sell, options, stop-loss, and more — all gamified with XP, achievements, and leaderboards.
          </p>
          <div className="flex items-center justify-center gap-4">
            <Link
              href="/register"
              className="rounded-md bg-primary px-8 py-3 text-lg font-medium text-primary-foreground hover:bg-primary/90 transition-colors"
            >
              Start with $100,000 Virtual Cash
            </Link>
          </div>
        </section>

        <section className="container mx-auto px-4 py-16">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {[
              { icon: TrendingUp, title: "Real Prices", desc: "Trade ASX & US stocks with live market data from NYSE, NASDAQ, and ASX" },
              { icon: BookOpen, title: "Learn by Doing", desc: "20 interactive lessons, quizzes, and a glossary covering everything from basics to options" },
              { icon: Trophy, title: "Gamified Progress", desc: "Earn XP, unlock 40 achievements, compete on leaderboards, complete daily challenges" },
              { icon: Shield, title: "Zero Risk", desc: "Practice with $100K virtual money. Make mistakes, learn, and build confidence" },
            ].map((feature) => (
              <div key={feature.title} className="rounded-lg border border-border bg-card p-6">
                <feature.icon className="h-8 w-8 text-primary mb-4" />
                <h3 className="text-lg font-bold mb-2">{feature.title}</h3>
                <p className="text-sm text-muted-foreground">{feature.desc}</p>
              </div>
            ))}
          </div>
        </section>
      </main>
    </div>
  );
}
