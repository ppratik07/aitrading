from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# Enums
class SignalType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class StrategyType(str, Enum):
    MOMENTUM = "MOMENTUM"
    MEAN_REVERSION = "MEAN_REVERSION"


class TradeStatus(str, Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"


class RiskTolerance(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# Signal Schemas
class SignalCreate(BaseModel):
    symbol: str
    signal_type: SignalType
    strategy: StrategyType
    entry_price: float
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    confidence: float = Field(ge=0, le=1)
    rationale: str
    metadata: Optional[Dict[str, Any]] = None


class SignalResponse(BaseModel):
    id: int
    symbol: str
    signal_type: str
    strategy: str
    entry_price: float
    target_price: Optional[float]
    stop_loss: Optional[float]
    confidence: float
    rationale: str
    created_at: datetime
    is_active: bool
    metadata: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True


# Trade Schemas
class TradeCreate(BaseModel):
    symbol: str
    action: str
    quantity: float
    entry_price: float
    strategy: Optional[str] = None
    signal_id: Optional[int] = None
    notes: Optional[str] = None


class TradeUpdate(BaseModel):
    exit_price: Optional[float] = None
    exit_time: Optional[datetime] = None
    status: Optional[TradeStatus] = None
    notes: Optional[str] = None


class TradeResponse(BaseModel):
    id: int
    user_id: int
    symbol: str
    action: str
    quantity: float
    entry_price: float
    exit_price: Optional[float]
    entry_time: datetime
    exit_time: Optional[datetime]
    strategy: Optional[str]
    profit_loss: Optional[float]
    profit_loss_percent: Optional[float]
    status: str
    notes: Optional[str]
    
    class Config:
        from_attributes = True


# Journal Schemas
class JournalEntryCreate(BaseModel):
    trade_id: Optional[int] = None
    entry_type: str = "TRADE"
    content: str
    mood: Optional[str] = None
    lessons_learned: Optional[str] = None


class JournalEntryResponse(BaseModel):
    id: int
    user_id: int
    trade_id: Optional[int]
    entry_type: str
    content: str
    mood: Optional[str]
    lessons_learned: Optional[str]
    ai_insights: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Market Summary Schemas
class MarketSummaryResponse(BaseModel):
    id: int
    summary: str
    key_events: Optional[Dict[str, Any]]
    market_sentiment: Optional[str]
    top_movers: Optional[Dict[str, Any]]
    ai_recommendations: Optional[str]
    created_at: datetime
    summary_date: datetime
    
    class Config:
        from_attributes = True


# Watchlist Schemas
class WatchlistCreate(BaseModel):
    symbol: str
    notes: Optional[str] = None


class WatchlistResponse(BaseModel):
    id: int
    user_id: int
    symbol: str
    added_at: datetime
    notes: Optional[str]
    
    class Config:
        from_attributes = True


# User Preference Schemas
class UserPreferenceUpdate(BaseModel):
    preferred_strategies: Optional[List[str]] = None
    risk_tolerance: Optional[RiskTolerance] = None
    favorite_symbols: Optional[List[str]] = None
    trading_hours: Optional[Dict[str, Any]] = None
    notification_preferences: Optional[Dict[str, Any]] = None


class UserPreferenceResponse(BaseModel):
    id: int
    user_id: int
    preferred_strategies: Optional[Dict[str, Any]]
    risk_tolerance: str
    favorite_symbols: Optional[Dict[str, Any]]
    trading_hours: Optional[Dict[str, Any]]
    notification_preferences: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True


# Backtest Schemas
class BacktestRequest(BaseModel):
    strategy: StrategyType
    symbol: str
    start_date: datetime
    end_date: datetime
    initial_capital: float = 10000.0


class BacktestResponse(BaseModel):
    id: int
    strategy: str
    symbol: str
    start_date: datetime
    end_date: datetime
    initial_capital: float
    final_capital: float
    total_return: Optional[float]
    total_return_percent: Optional[float]
    total_trades: Optional[int]
    winning_trades: Optional[int]
    losing_trades: Optional[int]
    win_rate: Optional[float]
    max_drawdown: Optional[float]
    sharpe_ratio: Optional[float]
    results_data: Optional[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Personalized Suggestion Schema
class PersonalizedSuggestion(BaseModel):
    symbol: str
    suggested_action: SignalType
    confidence: float
    reason: str
    strategy: StrategyType
    expected_return: Optional[float] = None
    risk_level: str
