import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, Numeric, Text, ForeignKey,
    Index, UniqueConstraint, Enum as SAEnum, JSON
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID, JSONB
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class UserModel(Base):
    __tablename__ = "users"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    display_name = Column(String(100), nullable=False, default="")
    xp = Column(Integer, nullable=False, default=0)
    level = Column(Integer, nullable=False, default=1)
    streak_days = Column(Integer, nullable=False, default=0)
    last_active_date = Column(DateTime, nullable=True)
    xp_earned_today = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    is_active = Column(Boolean, nullable=False, default=True)

    portfolios = relationship("PortfolioModel", back_populates="user")


class PortfolioModel(Base):
    __tablename__ = "portfolios"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(100), nullable=False, default="My Portfolio")
    cash_balance = Column(Numeric(15, 2), nullable=False, default=Decimal("100000.00"))
    initial_balance = Column(Numeric(15, 2), nullable=False, default=Decimal("100000.00"))
    realized_pnl = Column(Numeric(15, 2), nullable=False, default=Decimal("0"))
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    user = relationship("UserModel", back_populates="portfolios")
    holdings = relationship("HoldingModel", back_populates="portfolio")


class HoldingModel(Base):
    __tablename__ = "holdings"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    portfolio_id = Column(PGUUID(as_uuid=True), ForeignKey("portfolios.id"), nullable=False, index=True)
    ticker = Column(String(20), nullable=False)
    exchange = Column(String(10), nullable=False, default="US")
    quantity = Column(Integer, nullable=False, default=0)
    avg_cost = Column(Numeric(15, 4), nullable=False, default=Decimal("0"))
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    portfolio = relationship("PortfolioModel", back_populates="holdings")
    __table_args__ = (UniqueConstraint("portfolio_id", "ticker", name="uq_holding_portfolio_ticker"),)


class OrderModel(Base):
    __tablename__ = "orders"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    portfolio_id = Column(PGUUID(as_uuid=True), ForeignKey("portfolios.id"), nullable=False)
    ticker = Column(String(20), nullable=False)
    exchange = Column(String(10), nullable=False, default="US")
    order_type = Column(String(20), nullable=False, default="market")
    side = Column(String(10), nullable=False)
    quantity = Column(Integer, nullable=False)
    limit_price = Column(Numeric(15, 4), nullable=True)
    stop_price = Column(Numeric(15, 4), nullable=True)
    filled_quantity = Column(Integer, nullable=False, default=0)
    filled_avg_price = Column(Numeric(15, 4), nullable=True)
    status = Column(String(20), nullable=False, default="pending")
    idempotency_key = Column(String(100), nullable=True, unique=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)


class TradeModel(Base):
    __tablename__ = "trades"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(PGUUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    portfolio_id = Column(PGUUID(as_uuid=True), ForeignKey("portfolios.id"), nullable=False)
    ticker = Column(String(20), nullable=False)
    exchange = Column(String(10), nullable=False, default="US")
    side = Column(String(10), nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Numeric(15, 4), nullable=False)
    total_value = Column(Numeric(15, 2), nullable=False)
    fee = Column(Numeric(15, 2), nullable=False, default=Decimal("0"))
    executed_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class OptionsTradeModel(Base):
    __tablename__ = "options_trades"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    portfolio_id = Column(PGUUID(as_uuid=True), ForeignKey("portfolios.id"), nullable=False)
    ticker = Column(String(20), nullable=False)
    option_type = Column(String(10), nullable=False)  # call / put
    side = Column(String(10), nullable=False)  # buy / sell
    strike_price = Column(Numeric(15, 4), nullable=False)
    expiry_date = Column(DateTime, nullable=False)
    premium = Column(Numeric(15, 4), nullable=False)
    contracts = Column(Integer, nullable=False, default=1)
    status = Column(String(20), nullable=False, default="open")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class WatchlistModel(Base):
    __tablename__ = "watchlists"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(100), nullable=False, default="My Watchlist")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    items = relationship("WatchlistItemModel", back_populates="watchlist", cascade="all, delete-orphan")


class WatchlistItemModel(Base):
    __tablename__ = "watchlist_items"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    watchlist_id = Column(PGUUID(as_uuid=True), ForeignKey("watchlists.id", ondelete="CASCADE"), nullable=False, index=True)
    ticker = Column(String(20), nullable=False)
    exchange = Column(String(10), nullable=False, default="US")
    added_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    watchlist = relationship("WatchlistModel", back_populates="items")
    __table_args__ = (UniqueConstraint("watchlist_id", "ticker", name="uq_watchlist_ticker"),)


class EventStoreModel(Base):
    __tablename__ = "event_store"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    aggregate_id = Column(PGUUID(as_uuid=True), nullable=False, index=True)
    event_type = Column(String(100), nullable=False, index=True)
    payload = Column(JSONB, nullable=False)
    version = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class XPTransactionModel(Base):
    __tablename__ = "xp_transactions"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    amount = Column(Integer, nullable=False)
    source = Column(String(50), nullable=False)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class AchievementModel(Base):
    __tablename__ = "achievements"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    key = Column(String(50), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(20), nullable=False, default="trading")
    xp_reward = Column(Integer, nullable=False, default=0)
    icon = Column(String(10), nullable=False, default="star")
    requirement_type = Column(String(50), nullable=False)
    requirement_value = Column(Integer, nullable=False, default=1)


class UserAchievementModel(Base):
    __tablename__ = "user_achievements"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    achievement_id = Column(PGUUID(as_uuid=True), ForeignKey("achievements.id"), nullable=False)
    unlocked_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    __table_args__ = (UniqueConstraint("user_id", "achievement_id", name="uq_user_achievement"),)


class DailyChallengeModel(Base):
    __tablename__ = "daily_challenges"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    date = Column(DateTime, nullable=False, index=True)
    difficulty = Column(String(10), nullable=False)
    challenge_type = Column(String(50), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    target_value = Column(Integer, nullable=False, default=1)
    xp_reward = Column(Integer, nullable=False)
    metadata_ = Column("metadata", JSONB, nullable=True)


class UserDailyChallengeModel(Base):
    __tablename__ = "user_daily_challenges"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    challenge_id = Column(PGUUID(as_uuid=True), ForeignKey("daily_challenges.id"), nullable=False)
    progress = Column(Integer, nullable=False, default=0)
    completed = Column(Boolean, nullable=False, default=False)
    completed_at = Column(DateTime, nullable=True)
    __table_args__ = (UniqueConstraint("user_id", "challenge_id", name="uq_user_challenge"),)


class LeaderboardSnapshotModel(Base):
    __tablename__ = "leaderboard_snapshots"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    board_type = Column(String(20), nullable=False)
    period = Column(String(20), nullable=False)
    score = Column(Numeric(15, 4), nullable=False)
    rank = Column(Integer, nullable=False)
    snapshot_date = Column(DateTime, nullable=False, index=True)


class LessonModel(Base):
    __tablename__ = "lessons"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    module = Column(String(100), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(100), unique=True, nullable=False)
    content = Column(Text, nullable=False)
    order_index = Column(Integer, nullable=False, default=0)
    difficulty = Column(String(20), nullable=False, default="beginner")
    xp_reward = Column(Integer, nullable=False, default=50)
    estimated_minutes = Column(Integer, nullable=False, default=5)


class QuizQuestionModel(Base):
    __tablename__ = "quiz_questions"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lesson_id = Column(PGUUID(as_uuid=True), ForeignKey("lessons.id"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    options = Column(JSONB, nullable=False)
    correct_index = Column(Integer, nullable=False)
    explanation = Column(Text, nullable=True)
    order_index = Column(Integer, nullable=False, default=0)


class UserLessonProgressModel(Base):
    __tablename__ = "user_lesson_progress"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    lesson_id = Column(PGUUID(as_uuid=True), ForeignKey("lessons.id"), nullable=False)
    completed = Column(Boolean, nullable=False, default=False)
    quiz_score = Column(Numeric(5, 2), nullable=True)
    completed_at = Column(DateTime, nullable=True)
    __table_args__ = (UniqueConstraint("user_id", "lesson_id", name="uq_user_lesson"),)


class GlossaryModel(Base):
    __tablename__ = "glossary"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    term = Column(String(100), unique=True, nullable=False, index=True)
    definition = Column(Text, nullable=False)
    category = Column(String(50), nullable=False, default="general")
    related_terms = Column(JSONB, nullable=True)


class PriceHistoryModel(Base):
    __tablename__ = "price_history"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticker = Column(String(20), nullable=False, index=True)
    date = Column(DateTime, nullable=False)
    open = Column(Numeric(15, 4), nullable=False)
    high = Column(Numeric(15, 4), nullable=False)
    low = Column(Numeric(15, 4), nullable=False)
    close = Column(Numeric(15, 4), nullable=False)
    volume = Column(Integer, nullable=False)
    __table_args__ = (UniqueConstraint("ticker", "date", name="uq_price_ticker_date"),)


class StockMetadataModel(Base):
    __tablename__ = "stock_metadata"
    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticker = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    exchange = Column(String(10), nullable=False)
    sector = Column(String(100), nullable=True)
    industry = Column(String(200), nullable=True)
    market_cap = Column(Numeric(20, 2), nullable=True)
    currency = Column(String(10), nullable=False, default="USD")
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
