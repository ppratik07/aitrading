from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    trades = relationship("Trade", back_populates="user")
    journal_entries = relationship("JournalEntry", back_populates="user")
    watchlists = relationship("Watchlist", back_populates="user")
    user_preferences = relationship("UserPreference", back_populates="user", uselist=False)


class Trade(Base):
    """Trade model"""
    __tablename__ = "trades"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    symbol = Column(String, nullable=False, index=True)
    action = Column(String, nullable=False)  # BUY, SELL
    quantity = Column(Float, nullable=False)
    entry_price = Column(Float, nullable=False)
    exit_price = Column(Float)
    entry_time = Column(DateTime(timezone=True), server_default=func.now())
    exit_time = Column(DateTime(timezone=True))
    strategy = Column(String)
    signal_id = Column(Integer, ForeignKey("signals.id"))
    profit_loss = Column(Float)
    profit_loss_percent = Column(Float)
    status = Column(String, default="OPEN")  # OPEN, CLOSED
    notes = Column(Text)
    
    # Relationships
    user = relationship("User", back_populates="trades")
    signal = relationship("Signal", back_populates="trades")
    journal_entries = relationship("JournalEntry", back_populates="trade")


class Signal(Base):
    """Trading signal model"""
    __tablename__ = "signals"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, nullable=False, index=True)
    signal_type = Column(String, nullable=False)  # BUY, SELL
    strategy = Column(String, nullable=False)  # MOMENTUM, MEAN_REVERSION
    entry_price = Column(Float, nullable=False)
    target_price = Column(Float)
    stop_loss = Column(Float)
    confidence = Column(Float)
    rationale = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))
    is_active = Column(Boolean, default=True)
    metadata = Column(JSON)
    
    # Relationships
    trades = relationship("Trade", back_populates="signal")


class JournalEntry(Base):
    """Trading journal entry model"""
    __tablename__ = "journal_entries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    trade_id = Column(Integer, ForeignKey("trades.id"))
    entry_type = Column(String, default="TRADE")  # TRADE, WEEKLY, CUSTOM
    content = Column(Text, nullable=False)
    mood = Column(String)
    lessons_learned = Column(Text)
    ai_insights = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="journal_entries")
    trade = relationship("Trade", back_populates="journal_entries")


class Watchlist(Base):
    """User watchlist model"""
    __tablename__ = "watchlists"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    symbol = Column(String, nullable=False)
    added_at = Column(DateTime(timezone=True), server_default=func.now())
    notes = Column(Text)
    
    # Relationships
    user = relationship("User", back_populates="watchlists")


class MarketSummary(Base):
    """AI-generated market summary model"""
    __tablename__ = "market_summaries"
    
    id = Column(Integer, primary_key=True, index=True)
    summary = Column(Text, nullable=False)
    key_events = Column(JSON)
    market_sentiment = Column(String)
    top_movers = Column(JSON)
    ai_recommendations = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    summary_date = Column(DateTime(timezone=True), nullable=False)


class UserPreference(Base):
    """User preferences and behavior model"""
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    preferred_strategies = Column(JSON)
    risk_tolerance = Column(String, default="MEDIUM")  # LOW, MEDIUM, HIGH
    favorite_symbols = Column(JSON)
    trading_hours = Column(JSON)
    notification_preferences = Column(JSON)
    behavior_data = Column(JSON)  # Track user patterns
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="user_preferences")


class BacktestResult(Base):
    """Backtest results model"""
    __tablename__ = "backtest_results"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    strategy = Column(String, nullable=False)
    symbol = Column(String, nullable=False)
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    initial_capital = Column(Float, nullable=False)
    final_capital = Column(Float, nullable=False)
    total_return = Column(Float)
    total_return_percent = Column(Float)
    total_trades = Column(Integer)
    winning_trades = Column(Integer)
    losing_trades = Column(Integer)
    win_rate = Column(Float)
    max_drawdown = Column(Float)
    sharpe_ratio = Column(Float)
    results_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
