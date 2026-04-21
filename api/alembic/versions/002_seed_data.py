"""Seed achievements, lessons, glossary

Revision ID: 002
Revises: 001
Create Date: 2026-04-19

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from uuid import uuid4

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── ACHIEVEMENTS (40) ──
    achievements = sa.table(
        "achievements",
        sa.column("id", sa.String),
        sa.column("key", sa.String),
        sa.column("name", sa.String),
        sa.column("description", sa.String),
        sa.column("category", sa.String),
        sa.column("xp_reward", sa.Integer),
        sa.column("icon", sa.String),
        sa.column("requirement_type", sa.String),
        sa.column("requirement_value", sa.Integer),
    )

    achievement_data = [
        # Trading (10)
        {"key": "first_blood", "name": "First Blood", "description": "Execute your first trade", "category": "trading", "xp_reward": 50, "icon": "sword", "requirement_type": "trades_count", "requirement_value": 1},
        {"key": "ten_trades", "name": "Getting Started", "description": "Execute 10 trades", "category": "trading", "xp_reward": 100, "icon": "chart", "requirement_type": "trades_count", "requirement_value": 10},
        {"key": "fifty_trades", "name": "Active Trader", "description": "Execute 50 trades", "category": "trading", "xp_reward": 200, "icon": "fire", "requirement_type": "trades_count", "requirement_value": 50},
        {"key": "hundred_trades", "name": "Centurion", "description": "Execute 100 trades", "category": "trading", "xp_reward": 500, "icon": "trophy", "requirement_type": "trades_count", "requirement_value": 100},
        {"key": "first_profit", "name": "In The Green", "description": "Make your first profitable trade", "category": "trading", "xp_reward": 75, "icon": "dollar", "requirement_type": "profitable_trades", "requirement_value": 1},
        {"key": "diversified_3", "name": "Diversifier", "description": "Hold 3 different stocks", "category": "trading", "xp_reward": 100, "icon": "pie", "requirement_type": "unique_holdings", "requirement_value": 3},
        {"key": "diversified_10", "name": "Portfolio Manager", "description": "Hold 10 different stocks", "category": "trading", "xp_reward": 250, "icon": "briefcase", "requirement_type": "unique_holdings", "requirement_value": 10},
        {"key": "asx_trader", "name": "Down Under", "description": "Trade an ASX stock", "category": "trading", "xp_reward": 75, "icon": "globe", "requirement_type": "asx_trades", "requirement_value": 1},
        {"key": "limit_order", "name": "Patient Investor", "description": "Place a limit order", "category": "trading", "xp_reward": 50, "icon": "clock", "requirement_type": "limit_orders", "requirement_value": 1},
        {"key": "stop_loss", "name": "Risk Manager", "description": "Place a stop-loss order", "category": "trading", "xp_reward": 75, "icon": "shield", "requirement_type": "stop_loss_orders", "requirement_value": 1},

        # Learning (10)
        {"key": "first_lesson", "name": "Student", "description": "Complete your first lesson", "category": "learning", "xp_reward": 50, "icon": "book", "requirement_type": "lessons_completed", "requirement_value": 1},
        {"key": "five_lessons", "name": "Bookworm", "description": "Complete 5 lessons", "category": "learning", "xp_reward": 100, "icon": "books", "requirement_type": "lessons_completed", "requirement_value": 5},
        {"key": "ten_lessons", "name": "Scholar", "description": "Complete 10 lessons", "category": "learning", "xp_reward": 200, "icon": "grad", "requirement_type": "lessons_completed", "requirement_value": 10},
        {"key": "all_lessons", "name": "Valedictorian", "description": "Complete all lessons", "category": "learning", "xp_reward": 500, "icon": "crown", "requirement_type": "lessons_completed", "requirement_value": 20},
        {"key": "first_quiz", "name": "Quiz Taker", "description": "Pass your first quiz", "category": "learning", "xp_reward": 50, "icon": "check", "requirement_type": "quizzes_passed", "requirement_value": 1},
        {"key": "perfect_quiz", "name": "Perfect Score", "description": "Score 100% on a quiz", "category": "learning", "xp_reward": 150, "icon": "star", "requirement_type": "perfect_quizzes", "requirement_value": 1},
        {"key": "five_quizzes", "name": "Quiz Master", "description": "Pass 5 quizzes", "category": "learning", "xp_reward": 150, "icon": "brain", "requirement_type": "quizzes_passed", "requirement_value": 5},
        {"key": "module_basics", "name": "Basics Mastered", "description": "Complete the Stock Market Basics module", "category": "learning", "xp_reward": 200, "icon": "flag", "requirement_type": "module_complete_basics", "requirement_value": 1},
        {"key": "module_trading", "name": "Trading Pro", "description": "Complete the Trading Strategies module", "category": "learning", "xp_reward": 200, "icon": "rocket", "requirement_type": "module_complete_trading", "requirement_value": 1},
        {"key": "glossary_reader", "name": "Wordsmith", "description": "Look up 20 glossary terms", "category": "learning", "xp_reward": 50, "icon": "search", "requirement_type": "glossary_lookups", "requirement_value": 20},

        # Streak (5)
        {"key": "streak_3", "name": "Three-peat", "description": "Maintain a 3-day login streak", "category": "streak", "xp_reward": 100, "icon": "fire", "requirement_type": "streak_days", "requirement_value": 3},
        {"key": "streak_7", "name": "Week Warrior", "description": "Maintain a 7-day login streak", "category": "streak", "xp_reward": 250, "icon": "flame", "requirement_type": "streak_days", "requirement_value": 7},
        {"key": "streak_14", "name": "Fortnight Force", "description": "Maintain a 14-day streak", "category": "streak", "xp_reward": 400, "icon": "lightning", "requirement_type": "streak_days", "requirement_value": 14},
        {"key": "streak_30", "name": "Monthly Master", "description": "Maintain a 30-day streak", "category": "streak", "xp_reward": 500, "icon": "medal", "requirement_type": "streak_days", "requirement_value": 30},
        {"key": "streak_100", "name": "Unstoppable", "description": "Maintain a 100-day streak", "category": "streak", "xp_reward": 1000, "icon": "diamond", "requirement_type": "streak_days", "requirement_value": 100},

        # Milestone (10)
        {"key": "xp_100", "name": "First Hundred", "description": "Earn 100 XP", "category": "milestone", "xp_reward": 25, "icon": "star", "requirement_type": "total_xp", "requirement_value": 100},
        {"key": "xp_1000", "name": "XP Collector", "description": "Earn 1,000 XP", "category": "milestone", "xp_reward": 100, "icon": "gem", "requirement_type": "total_xp", "requirement_value": 1000},
        {"key": "xp_5000", "name": "XP Hoarder", "description": "Earn 5,000 XP", "category": "milestone", "xp_reward": 250, "icon": "treasure", "requirement_type": "total_xp", "requirement_value": 5000},
        {"key": "level_5", "name": "Level 5", "description": "Reach Level 5", "category": "milestone", "xp_reward": 100, "icon": "up", "requirement_type": "level", "requirement_value": 5},
        {"key": "level_10", "name": "Double Digits", "description": "Reach Level 10", "category": "milestone", "xp_reward": 250, "icon": "badge", "requirement_type": "level", "requirement_value": 10},
        {"key": "level_15", "name": "Veteran", "description": "Reach Level 15", "category": "milestone", "xp_reward": 400, "icon": "shield", "requirement_type": "level", "requirement_value": 15},
        {"key": "level_20", "name": "Legend", "description": "Reach Level 20", "category": "milestone", "xp_reward": 1000, "icon": "crown", "requirement_type": "level", "requirement_value": 20},
        {"key": "portfolio_110k", "name": "10% Growth", "description": "Grow portfolio to $110,000", "category": "milestone", "xp_reward": 200, "icon": "chart", "requirement_type": "portfolio_value", "requirement_value": 110000},
        {"key": "portfolio_150k", "name": "50% Growth", "description": "Grow portfolio to $150,000", "category": "milestone", "xp_reward": 500, "icon": "rocket", "requirement_type": "portfolio_value", "requirement_value": 150000},
        {"key": "portfolio_200k", "name": "Double Up", "description": "Grow portfolio to $200,000", "category": "milestone", "xp_reward": 1000, "icon": "money", "requirement_type": "portfolio_value", "requirement_value": 200000},

        # Hidden (5)
        {"key": "night_owl", "name": "Night Owl", "description": "Trade between midnight and 5 AM", "category": "hidden", "xp_reward": 50, "icon": "moon", "requirement_type": "night_trade", "requirement_value": 1},
        {"key": "speed_demon", "name": "Speed Demon", "description": "Execute 5 trades in 1 minute", "category": "hidden", "xp_reward": 100, "icon": "bolt", "requirement_type": "speed_trades", "requirement_value": 5},
        {"key": "challenge_sweep", "name": "Daily Sweep", "description": "Complete all 3 daily challenges", "category": "hidden", "xp_reward": 150, "icon": "broom", "requirement_type": "daily_sweep", "requirement_value": 1},
        {"key": "watchlist_full", "name": "Market Observer", "description": "Add 20 stocks to watchlists", "category": "hidden", "xp_reward": 75, "icon": "eye", "requirement_type": "watchlist_items", "requirement_value": 20},
        {"key": "comeback_kid", "name": "Comeback Kid", "description": "Recover from a 10% portfolio loss", "category": "hidden", "xp_reward": 200, "icon": "phoenix", "requirement_type": "comeback", "requirement_value": 1},
    ]

    for a in achievement_data:
        op.execute(achievements.insert().values(id=str(uuid4()), **a))

    # ── LESSONS (20) ──
    lessons = sa.table(
        "lessons",
        sa.column("id", sa.String),
        sa.column("module", sa.String),
        sa.column("title", sa.String),
        sa.column("slug", sa.String),
        sa.column("content", sa.String),
        sa.column("order_index", sa.Integer),
        sa.column("difficulty", sa.String),
        sa.column("xp_reward", sa.Integer),
        sa.column("estimated_minutes", sa.Integer),
    )

    lesson_data = [
        # Module 1: Stock Market Basics
        {"module": "Stock Market Basics", "title": "What is the Stock Market?", "slug": "what-is-stock-market", "content": "The stock market is a marketplace where shares of publicly traded companies are bought and sold. Think of it like a giant auction house where millions of people trade ownership stakes in companies every day.\n\n**Key Concepts:**\n- **Stocks (Shares)**: Small pieces of ownership in a company\n- **Exchanges**: Organized marketplaces (NYSE, NASDAQ, ASX)\n- **Buyers & Sellers**: Supply and demand drive prices\n- **Market Hours**: US markets: 9:30 AM - 4:00 PM ET; ASX: 10:00 AM - 4:00 PM AEST\n\n**Why do companies list on the stock market?**\nCompanies sell shares to raise money for growth, research, or paying off debt. When you buy a share, you become a part-owner of that company.\n\n**The Australian Securities Exchange (ASX)**\nThe ASX is Australia's primary stock exchange, home to companies like BHP, Commonwealth Bank (CBA), and CSL. ASX stocks use the .AX suffix (e.g., BHP.AX).", "order_index": 1, "difficulty": "beginner", "xp_reward": 50, "estimated_minutes": 5},
        {"module": "Stock Market Basics", "title": "Understanding Stock Prices", "slug": "understanding-stock-prices", "content": "Stock prices are determined by supply and demand. When more people want to buy a stock than sell it, the price goes up. When more want to sell, the price drops.\n\n**Key Price Terms:**\n- **Bid**: The highest price a buyer is willing to pay\n- **Ask**: The lowest price a seller is willing to accept\n- **Spread**: The difference between bid and ask\n- **Last Price**: The most recent transaction price\n\n**What moves stock prices?**\n1. **Company earnings** — Strong profits = higher prices\n2. **Economic data** — Interest rates, inflation, employment\n3. **News & events** — Product launches, scandals, mergers\n4. **Market sentiment** — Fear and greed drive short-term moves\n\n**Reading a Stock Quote:**\n- Open: Price at market open\n- High/Low: Day's range\n- Volume: Number of shares traded\n- Market Cap: Total value of all shares", "order_index": 2, "difficulty": "beginner", "xp_reward": 50, "estimated_minutes": 5},
        {"module": "Stock Market Basics", "title": "Types of Stocks", "slug": "types-of-stocks", "content": "Not all stocks are the same. Understanding different types helps you build a balanced portfolio.\n\n**By Size (Market Cap):**\n- **Large-cap**: $10B+ (Apple, BHP) — stable, lower risk\n- **Mid-cap**: $2B-$10B — moderate growth potential\n- **Small-cap**: Under $2B — higher risk, higher potential reward\n\n**By Style:**\n- **Growth Stocks**: Companies growing revenue fast (Tesla, NVDA). Usually don't pay dividends.\n- **Value Stocks**: Companies trading below their intrinsic value. Often pay dividends.\n- **Dividend Stocks**: Companies that regularly pay shareholders (CBA, Coca-Cola)\n\n**By Sector:**\nThe market is divided into 11 sectors: Technology, Healthcare, Financials, Energy, Consumer, Industrials, Materials, Utilities, Real Estate, Communication, Consumer Staples.\n\n**Blue Chip Stocks:**\nLarge, well-established companies with a history of reliable performance. Examples: Apple, Microsoft, BHP, CBA.", "order_index": 3, "difficulty": "beginner", "xp_reward": 50, "estimated_minutes": 5},
        {"module": "Stock Market Basics", "title": "How to Read Charts", "slug": "reading-charts", "content": "Charts are the visual language of the stock market. Learning to read them is essential.\n\n**Chart Types:**\n1. **Line Chart**: Simple — connects closing prices over time\n2. **Bar Chart (OHLC)**: Shows Open, High, Low, Close for each period\n3. **Candlestick Chart**: Most popular — same as bar but color-coded\n   - Green/hollow candle = price went UP (close > open)\n   - Red/filled candle = price went DOWN (close < open)\n\n**Key Chart Elements:**\n- **Time Frame**: 1 day, 1 week, 1 month, 1 year\n- **Volume Bars**: Height shows trading activity\n- **Moving Averages**: Smooth out price data (50-day, 200-day)\n\n**Support & Resistance:**\n- **Support**: A price level where buying tends to be strong (floor)\n- **Resistance**: A price level where selling tends to be strong (ceiling)\n\nWhen a stock breaks through resistance, it often signals further upward movement.", "order_index": 4, "difficulty": "beginner", "xp_reward": 50, "estimated_minutes": 7},

        # Module 2: Trading Fundamentals
        {"module": "Trading Fundamentals", "title": "Market Orders vs Limit Orders", "slug": "market-vs-limit-orders", "content": "Understanding order types is crucial before you start trading.\n\n**Market Order:**\n- Executes immediately at the best available price\n- Guaranteed execution, but price may vary\n- Use when: You want to buy/sell RIGHT NOW\n\n**Limit Order:**\n- Only executes at your specified price or better\n- Not guaranteed to fill — price may never reach your limit\n- Buy limit: Set below current price (buy cheaper)\n- Sell limit: Set above current price (sell higher)\n- Use when: You want a specific price\n\n**Stop-Loss Order:**\n- Triggers a market sell when price drops to your stop price\n- Protects against large losses\n- Example: Buy at $100, set stop-loss at $90 = max 10% loss\n\n**Which to use?**\n- Beginners: Start with market orders (simple, instant)\n- Intermediate: Use limit orders for better prices\n- Risk management: Always consider stop-losses", "order_index": 1, "difficulty": "beginner", "xp_reward": 50, "estimated_minutes": 5},
        {"module": "Trading Fundamentals", "title": "Buying and Selling Stocks", "slug": "buying-selling-stocks", "content": "The basic mechanics of trading stocks.\n\n**Buying (Going Long):**\n1. Research the stock\n2. Decide how many shares to buy\n3. Choose your order type (market/limit)\n4. Place the order\n5. Order fills → you own shares\n\n**Selling:**\n1. You must already own the shares\n2. Choose how many to sell\n3. Place a sell order\n4. Order fills → cash added to your account\n\n**Key Concepts:**\n- **Position**: Your holding in a specific stock\n- **Cost Basis**: Average price you paid per share\n- **P&L (Profit & Loss)**: Current value vs what you paid\n- **Unrealized P&L**: Paper gains/losses (haven't sold yet)\n- **Realized P&L**: Actual gains/losses (after selling)\n\n**FIFO (First In, First Out):**\nWhen you sell, the oldest shares are sold first. This matters for calculating your actual profit.", "order_index": 2, "difficulty": "beginner", "xp_reward": 50, "estimated_minutes": 5},
        {"module": "Trading Fundamentals", "title": "Portfolio Diversification", "slug": "portfolio-diversification", "content": "Don't put all your eggs in one basket.\n\n**What is Diversification?**\nSpreading investments across different stocks, sectors, and markets to reduce risk.\n\n**Why Diversify?**\n- One stock can crash, but a diversified portfolio absorbs the impact\n- Different sectors perform well at different times\n- Reduces overall portfolio volatility\n\n**How to Diversify:**\n1. **Across Sectors**: Tech + Healthcare + Finance + Energy\n2. **Across Markets**: US stocks + Australian stocks\n3. **Across Sizes**: Large-cap + mid-cap + small-cap\n4. **Across Styles**: Growth + value + dividend\n\n**The 5% Rule:**\nNo single stock should be more than 5-10% of your portfolio.\n\n**Portfolio Allocation Example:**\n- 40% Large-cap US (AAPL, MSFT, GOOGL)\n- 25% Australian (BHP, CBA, CSL)\n- 20% Growth (TSLA, NVDA)\n- 15% Cash reserve", "order_index": 3, "difficulty": "beginner", "xp_reward": 50, "estimated_minutes": 5},
        {"module": "Trading Fundamentals", "title": "Understanding Risk", "slug": "understanding-risk", "content": "Every investment carries risk. The key is managing it.\n\n**Types of Risk:**\n- **Market Risk**: The entire market drops (recession, crisis)\n- **Company Risk**: A specific company underperforms\n- **Sector Risk**: An entire sector declines (tech crash)\n- **Currency Risk**: Exchange rate changes affect returns\n\n**Risk Management Tools:**\n1. **Stop-Loss Orders**: Auto-sell at a set price to limit losses\n2. **Position Sizing**: Never put too much in one trade\n3. **Diversification**: Spread risk across investments\n4. **Cash Reserve**: Keep some cash for opportunities\n\n**Risk-Reward Ratio:**\nBefore every trade, ask: What can I gain vs what can I lose?\n- 1:2 ratio = Risk $1 to potentially gain $2 (good)\n- 1:1 ratio = Risk equals reward (okay)\n- 2:1 ratio = Risk $2 to gain $1 (bad)\n\n**The 2% Rule:**\nNever risk more than 2% of your total portfolio on a single trade.", "order_index": 4, "difficulty": "intermediate", "xp_reward": 50, "estimated_minutes": 7},

        # Module 3: Options Basics
        {"module": "Options Basics", "title": "What Are Options?", "slug": "what-are-options", "content": "Options give you the RIGHT (but not obligation) to buy or sell a stock at a specific price.\n\n**Two Types:**\n1. **Call Option**: Right to BUY at the strike price\n   - You profit when the stock goes UP\n   - Buy calls when you're bullish\n\n2. **Put Option**: Right to SELL at the strike price\n   - You profit when the stock goes DOWN\n   - Buy puts when you're bearish or for protection\n\n**Key Terms:**\n- **Strike Price**: The price at which you can buy/sell\n- **Premium**: The cost of the option contract\n- **Expiry Date**: When the option expires\n- **Contract**: Each option covers 100 shares\n\n**Example:**\nStock XYZ trades at $100. You buy a $105 call for $2 premium.\n- If stock rises to $110: Option worth $5, profit = $3 per share ($300 per contract)\n- If stock stays below $105: Option expires worthless, you lose $200 (premium paid)", "order_index": 1, "difficulty": "intermediate", "xp_reward": 75, "estimated_minutes": 8},
        {"module": "Options Basics", "title": "Calls and Puts in Practice", "slug": "calls-puts-practice", "content": "Let's walk through real scenarios with calls and puts.\n\n**Buying a Call (Bullish Bet):**\nYou think AAPL ($180) will rise. You buy a $185 call expiring in 30 days for $3.\n- Cost: $3 × 100 = $300\n- Break-even: $185 + $3 = $188\n- If AAPL hits $195: Value = ($195-$185) × 100 = $1,000. Profit = $700\n- Max loss: $300 (the premium)\n\n**Buying a Put (Bearish Bet / Insurance):**\nYou own BHP.AX ($45) and want protection. Buy a $42 put for $1.\n- Cost: $1 × 100 = $100\n- If BHP drops to $38: Put value = ($42-$38) × 100 = $400. Profit = $300\n- If BHP stays above $42: You lose the $100 premium (insurance cost)\n\n**Key Insight:**\nOptions amplify both gains AND losses. A 5% stock move can mean a 50%+ option move. This is called leverage.\n\n**In Paper Trading:**\nPractice options with virtual money to understand the mechanics before risking real capital.", "order_index": 2, "difficulty": "intermediate", "xp_reward": 75, "estimated_minutes": 8},

        # Module 4: Technical Analysis
        {"module": "Technical Analysis", "title": "Introduction to Technical Analysis", "slug": "intro-technical-analysis", "content": "Technical analysis uses price charts and indicators to predict future price movements.\n\n**Core Principle:**\nPrice reflects all known information. Past price patterns tend to repeat.\n\n**vs Fundamental Analysis:**\n- Technical: What is the price DOING? (charts, patterns)\n- Fundamental: What is the company WORTH? (earnings, revenue)\n\n**Key Tools:**\n1. **Trend Lines**: Connect price highs or lows to identify direction\n2. **Moving Averages**: Smooth price data\n   - SMA (Simple): Average of last N days\n   - EMA (Exponential): Weights recent prices more heavily\n3. **Volume**: Confirms price movements\n   - Rising price + high volume = strong move\n   - Rising price + low volume = weak move\n\n**The Trend is Your Friend:**\n- Uptrend: Higher highs and higher lows\n- Downtrend: Lower highs and lower lows\n- Sideways: Range-bound trading", "order_index": 1, "difficulty": "intermediate", "xp_reward": 75, "estimated_minutes": 8},
        {"module": "Technical Analysis", "title": "Common Chart Patterns", "slug": "chart-patterns", "content": "Recognizable patterns that signal potential price moves.\n\n**Reversal Patterns (trend changes):**\n- **Head and Shoulders**: Three peaks, middle highest. Signals bearish reversal.\n- **Double Top**: Two peaks at same level. Bearish signal.\n- **Double Bottom**: Two troughs at same level. Bullish signal.\n\n**Continuation Patterns (trend continues):**\n- **Triangle**: Converging trend lines. Breakout direction = trend continuation.\n- **Flag/Pennant**: Brief consolidation after sharp move.\n- **Channel**: Parallel trend lines, price bounces between them.\n\n**Candlestick Patterns:**\n- **Doji**: Open = Close. Indicates indecision.\n- **Hammer**: Small body, long lower wick. Bullish reversal at bottom.\n- **Engulfing**: Large candle completely covers previous. Strong signal.\n\n**Important:**\nNo pattern works 100% of the time. Use them as one tool among many, and always manage your risk.", "order_index": 2, "difficulty": "intermediate", "xp_reward": 75, "estimated_minutes": 8},

        # Module 5: Investment Strategies
        {"module": "Investment Strategies", "title": "Buy and Hold Strategy", "slug": "buy-and-hold", "content": "The simplest and historically most successful strategy for most investors.\n\n**How It Works:**\n1. Research and select quality companies\n2. Buy shares\n3. Hold for years (through ups and downs)\n4. Let compounding do the work\n\n**Why It Works:**\n- The stock market has historically returned ~10% per year\n- Timing the market is nearly impossible\n- Trading fees and taxes eat into short-term profits\n- Great companies grow over time\n\n**Famous Buy-and-Hold Investors:**\n- Warren Buffett: 'Our favorite holding period is forever'\n- Peter Lynch: 'Time in the market beats timing the market'\n\n**Best For:**\n- Long-term wealth building\n- Low-maintenance investing\n- Beginners who want proven results\n\n**Risks:**\n- Requires patience through market downturns\n- Need to pick quality companies\n- Still need to review holdings periodically", "order_index": 1, "difficulty": "beginner", "xp_reward": 50, "estimated_minutes": 5},
        {"module": "Investment Strategies", "title": "Dollar-Cost Averaging", "slug": "dollar-cost-averaging", "content": "Invest a fixed amount at regular intervals, regardless of price.\n\n**How It Works:**\nInvest $500 every month into the same stock(s).\n- Month 1: Stock at $50 → buy 10 shares\n- Month 2: Stock at $40 → buy 12.5 shares\n- Month 3: Stock at $60 → buy 8.3 shares\n- Average cost: $48.39 (lower than simple average of $50)\n\n**Benefits:**\n- Removes emotion from investing\n- Buys more shares when prices are low\n- No need to time the market\n- Builds investing discipline\n\n**Dollar-Cost Averaging vs Lump Sum:**\n- DCA: Lower risk, smoother returns\n- Lump Sum: Higher expected returns (market tends to go up)\n- DCA wins psychologically — easier to stick with\n\n**Best For:**\n- Regular income investors (salary → investment)\n- Risk-averse beginners\n- Long-term wealth building", "order_index": 2, "difficulty": "beginner", "xp_reward": 50, "estimated_minutes": 5},
        {"module": "Investment Strategies", "title": "Swing Trading", "slug": "swing-trading", "content": "Holding positions for days to weeks, capturing medium-term price swings.\n\n**How It Works:**\n1. Identify stocks in a trend\n2. Enter on a pullback (buy the dip in an uptrend)\n3. Hold for 2-14 days\n4. Exit at resistance or on reversal signals\n\n**Key Differences from Day Trading:**\n- Hold overnight (accept overnight risk)\n- Fewer trades = lower fees\n- Less time-intensive (check once or twice daily)\n- Use daily/4-hour charts instead of minute charts\n\n**Swing Trading Indicators:**\n- RSI (Relative Strength Index): Overbought >70, Oversold <30\n- MACD: Trend and momentum indicator\n- Bollinger Bands: Volatility-based channels\n\n**Risk Management for Swing Trading:**\n- Always use stop-losses\n- Risk max 2% per trade\n- Aim for 2:1 reward-to-risk ratio\n- Don't hold through earnings announcements (too volatile)", "order_index": 3, "difficulty": "intermediate", "xp_reward": 75, "estimated_minutes": 7},
        {"module": "Investment Strategies", "title": "Value Investing", "slug": "value-investing", "content": "Finding stocks trading below their intrinsic value.\n\n**Philosophy:**\nThe market sometimes misprices stocks. Patient investors can buy quality companies at a discount and profit when the market corrects.\n\n**Key Metrics:**\n- **P/E Ratio**: Price / Earnings. Lower = potentially undervalued.\n  - Market average: ~20. Below 15 may be undervalued.\n- **P/B Ratio**: Price / Book Value. Below 1 = trading below assets.\n- **Dividend Yield**: Annual dividend / stock price. Higher = more income.\n- **Debt-to-Equity**: Total debt / shareholder equity. Lower = less risky.\n\n**Famous Value Investors:**\n- Benjamin Graham (The Intelligent Investor)\n- Warren Buffett (Berkshire Hathaway)\n\n**Margin of Safety:**\nOnly buy when price is significantly below your estimate of intrinsic value. This buffer protects against errors in your analysis.\n\n**Best For:**\n- Patient investors with long time horizons\n- Those who enjoy financial analysis\n- Building wealth steadily over decades", "order_index": 4, "difficulty": "intermediate", "xp_reward": 75, "estimated_minutes": 7},

        # Module 6: Market Psychology
        {"module": "Market Psychology", "title": "Fear and Greed", "slug": "fear-and-greed", "content": "Emotions are the biggest enemy of successful investing.\n\n**Fear:**\n- Causes panic selling during market drops\n- Makes you miss opportunities\n- Leads to selling winners too early\n\n**Greed:**\n- Causes buying at market tops (FOMO)\n- Makes you hold losers too long (hoping for recovery)\n- Leads to excessive risk-taking\n\n**The Fear & Greed Cycle:**\n1. Market rises → Optimism → Greed → Euphoria (market top)\n2. Market falls → Anxiety → Fear → Panic (market bottom)\n3. Smart money buys at fear, sells at greed\n\n**How to Manage Emotions:**\n1. Have a written trading plan\n2. Use stop-losses (removes emotion from selling)\n3. Don't check your portfolio every hour\n4. Remember: temporary drops are normal\n5. Paper trading helps build emotional discipline\n\n**Warren Buffett:**\n'Be fearful when others are greedy, and greedy when others are fearful.'", "order_index": 1, "difficulty": "beginner", "xp_reward": 50, "estimated_minutes": 5},
        {"module": "Market Psychology", "title": "Common Trading Mistakes", "slug": "common-trading-mistakes", "content": "Learn from others' mistakes so you don't repeat them.\n\n**Top 10 Beginner Mistakes:**\n\n1. **No plan**: Trading without a strategy\n2. **Overtrading**: Making too many trades (fees add up)\n3. **Chasing hot tips**: Buying because someone said so\n4. **Ignoring risk**: No stop-losses, too much in one stock\n5. **FOMO buying**: Buying after a big run-up\n6. **Revenge trading**: Making impulsive trades after a loss\n7. **Moving stop-losses**: Widening stops to avoid being stopped out\n8. **Averaging down blindly**: Buying more of a losing stock without analysis\n9. **Ignoring fees**: Transaction costs eat into returns\n10. **Not learning**: Repeating the same mistakes\n\n**How Paper Trading Helps:**\n- Make mistakes with fake money\n- Develop discipline before risking real capital\n- Test strategies without financial consequences\n- Build confidence through practice\n\n**Rule of Thumb:**\nPaper trade for at least 3 months before considering real money.", "order_index": 2, "difficulty": "beginner", "xp_reward": 50, "estimated_minutes": 5},
    ]

    for i, l in enumerate(lesson_data):
        op.execute(lessons.insert().values(id=str(uuid4()), **l))

    # ── GLOSSARY (30 terms) ──
    glossary = sa.table(
        "glossary",
        sa.column("id", sa.String),
        sa.column("term", sa.String),
        sa.column("definition", sa.String),
        sa.column("category", sa.String),
        sa.column("related_terms", sa.String),
    )

    glossary_data = [
        {"term": "Stock", "definition": "A share of ownership in a company. When you buy a stock, you become a part-owner of that company.", "category": "basics", "related_terms": '["Share", "Equity"]'},
        {"term": "Portfolio", "definition": "A collection of all your investments. Your portfolio might include stocks, bonds, cash, and other assets.", "category": "basics", "related_terms": '["Holdings", "Positions"]'},
        {"term": "Bull Market", "definition": "A market condition where prices are rising or expected to rise. The term comes from how a bull attacks — thrusting its horns upward.", "category": "market", "related_terms": '["Bear Market", "Rally"]'},
        {"term": "Bear Market", "definition": "A market condition where prices are falling 20% or more from recent highs. Named after how a bear attacks — swiping downward.", "category": "market", "related_terms": '["Bull Market", "Correction"]'},
        {"term": "Dividend", "definition": "A portion of a company's profits paid to shareholders, usually quarterly. Not all stocks pay dividends.", "category": "basics", "related_terms": '["Yield", "Payout Ratio"]'},
        {"term": "Market Cap", "definition": "The total value of a company's outstanding shares. Calculated as share price × number of shares.", "category": "basics", "related_terms": '["Large-cap", "Small-cap"]'},
        {"term": "P/E Ratio", "definition": "Price-to-Earnings ratio. A stock's price divided by its earnings per share. Used to evaluate if a stock is over or undervalued.", "category": "analysis", "related_terms": '["Valuation", "EPS"]'},
        {"term": "Volume", "definition": "The number of shares traded during a specific period. High volume often confirms price movements.", "category": "trading", "related_terms": '["Liquidity", "Turnover"]'},
        {"term": "Bid", "definition": "The highest price a buyer is willing to pay for a stock at any given moment.", "category": "trading", "related_terms": '["Ask", "Spread"]'},
        {"term": "Ask", "definition": "The lowest price a seller is willing to accept for a stock at any given moment.", "category": "trading", "related_terms": '["Bid", "Spread"]'},
        {"term": "Spread", "definition": "The difference between the bid (buy) and ask (sell) price. Tighter spreads indicate higher liquidity.", "category": "trading", "related_terms": '["Bid", "Ask", "Liquidity"]'},
        {"term": "Stop-Loss", "definition": "An order to automatically sell a stock when it drops to a certain price. Used to limit potential losses.", "category": "orders", "related_terms": '["Limit Order", "Risk Management"]'},
        {"term": "Limit Order", "definition": "An order to buy or sell at a specific price or better. Only executes when the market reaches your price.", "category": "orders", "related_terms": '["Market Order", "Stop-Loss"]'},
        {"term": "Market Order", "definition": "An order to buy or sell immediately at the best available price. Guarantees execution but not price.", "category": "orders", "related_terms": '["Limit Order"]'},
        {"term": "Volatility", "definition": "A measure of how much a stock's price fluctuates. Higher volatility = bigger price swings = higher risk.", "category": "analysis", "related_terms": '["Beta", "Risk"]'},
        {"term": "Liquidity", "definition": "How easily a stock can be bought or sold without affecting its price. High volume stocks are more liquid.", "category": "market", "related_terms": '["Volume", "Spread"]'},
        {"term": "IPO", "definition": "Initial Public Offering. When a company first sells shares to the public on a stock exchange.", "category": "market", "related_terms": '["Public Company", "Listing"]'},
        {"term": "ETF", "definition": "Exchange-Traded Fund. A basket of stocks that trades like a single stock. Provides instant diversification.", "category": "basics", "related_terms": '["Index Fund", "Diversification"]'},
        {"term": "Blue Chip", "definition": "A large, well-established company with a history of reliable performance. Examples: Apple, BHP, Microsoft.", "category": "basics", "related_terms": '["Large-cap", "Dividend"]'},
        {"term": "Short Selling", "definition": "Borrowing shares to sell them, hoping to buy back at a lower price. Profits from falling prices. High risk.", "category": "trading", "related_terms": '["Long Position", "Bear Market"]'},
        {"term": "Call Option", "definition": "A contract giving the right to BUY a stock at a specific price before a certain date. Profits from rising prices.", "category": "options", "related_terms": '["Put Option", "Strike Price", "Premium"]'},
        {"term": "Put Option", "definition": "A contract giving the right to SELL a stock at a specific price before a certain date. Profits from falling prices.", "category": "options", "related_terms": '["Call Option", "Strike Price", "Premium"]'},
        {"term": "Strike Price", "definition": "The price at which an option can be exercised (the agreed buy/sell price in the contract).", "category": "options", "related_terms": '["Call Option", "Put Option"]'},
        {"term": "Premium", "definition": "The price paid to buy an option contract. This is the maximum amount you can lose when buying options.", "category": "options", "related_terms": '["Options", "Strike Price"]'},
        {"term": "FIFO", "definition": "First In, First Out. An accounting method where the oldest shares are sold first when calculating gains/losses.", "category": "accounting", "related_terms": '["Cost Basis", "Capital Gains"]'},
        {"term": "Unrealized P&L", "definition": "Paper profit or loss on positions you still hold. It becomes realized when you sell.", "category": "accounting", "related_terms": '["Realized P&L", "Cost Basis"]'},
        {"term": "Moving Average", "definition": "The average price over a set number of periods, creating a smooth line on a chart. Common: 50-day and 200-day.", "category": "analysis", "related_terms": '["SMA", "EMA", "Technical Analysis"]'},
        {"term": "RSI", "definition": "Relative Strength Index. Measures if a stock is overbought (>70) or oversold (<30). Range: 0-100.", "category": "analysis", "related_terms": '["Technical Analysis", "Momentum"]'},
        {"term": "Dollar-Cost Averaging", "definition": "Investing a fixed amount at regular intervals regardless of price. Reduces impact of volatility over time.", "category": "strategies", "related_terms": '["Buy and Hold", "Risk Management"]'},
        {"term": "Margin of Safety", "definition": "The difference between a stock's intrinsic value and its market price. A buffer against errors in analysis.", "category": "strategies", "related_terms": '["Value Investing", "Intrinsic Value"]'},
    ]

    for g in glossary_data:
        op.execute(glossary.insert().values(id=str(uuid4()), **g))


def downgrade() -> None:
    op.execute("DELETE FROM glossary")
    op.execute("DELETE FROM lessons")
    op.execute("DELETE FROM achievements")
