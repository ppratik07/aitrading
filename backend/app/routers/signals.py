from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List
from datetime import datetime, timedelta

from app.database import get_db
from app.models import User, Signal
from app.schemas import SignalResponse
from app.auth import get_current_active_user
from app.market_data import MarketDataService
from app.strategies import SignalEngine
from app.ai_service import AIService
from app.websocket import manager

router = APIRouter(prefix="/api/signals", tags=["signals"])
market_service = MarketDataService()
signal_engine = SignalEngine()
ai_service = AIService()


@router.get("/generate/{symbol}", response_model=List[SignalResponse])
async def generate_signals(
    symbol: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate trading signals for a symbol"""
    
    # Get market data
    market_data = await market_service.get_market_data(
        symbol=symbol,
        timespan="minute",
        period=7
    )
    
    if market_data.empty:
        return []
    
    # Generate signals
    signals = await signal_engine.generate_signals(symbol, market_data)
    
    db_signals = []
    for signal_data in signals:
        # Get market context for rationale
        market_context = await market_service.get_market_context(symbol)
        
        # Enhance rationale with AI
        enhanced_rationale = await ai_service.generate_trade_rationale(
            signal=signal_data,
            market_context=market_context
        )
        
        # Create signal in database
        db_signal = Signal(
            symbol=signal_data['symbol'],
            signal_type=signal_data['signal_type'],
            strategy=signal_data['strategy'],
            entry_price=signal_data['entry_price'],
            target_price=signal_data.get('target_price'),
            stop_loss=signal_data.get('stop_loss'),
            confidence=signal_data['confidence'],
            rationale=enhanced_rationale,
            metadata=signal_data.get('metadata'),
            expires_at=datetime.now() + timedelta(hours=24)
        )
        
        db.add(db_signal)
        db_signals.append(db_signal)
    
    await db.commit()
    
    # Broadcast signals via WebSocket
    for db_signal in db_signals:
        await db.refresh(db_signal)
        background_tasks.add_task(
            manager.broadcast_signal,
            signal={
                "id": db_signal.id,
                "symbol": db_signal.symbol,
                "signal_type": db_signal.signal_type,
                "strategy": db_signal.strategy,
                "entry_price": db_signal.entry_price,
                "target_price": db_signal.target_price,
                "stop_loss": db_signal.stop_loss,
                "confidence": db_signal.confidence,
                "rationale": db_signal.rationale
            }
        )
    
    return db_signals


@router.get("", response_model=List[SignalResponse])
async def get_signals(
    active_only: bool = True,
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get trading signals"""
    
    query = select(Signal)
    
    if active_only:
        query = query.where(
            Signal.is_active == True,
            Signal.expires_at > datetime.now()
        )
    
    query = query.order_by(desc(Signal.created_at)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    signals = result.scalars().all()
    
    return signals


@router.get("/{symbol}", response_model=List[SignalResponse])
async def get_signals_for_symbol(
    symbol: str,
    active_only: bool = True,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get signals for a specific symbol"""
    
    query = select(Signal).where(Signal.symbol == symbol)
    
    if active_only:
        query = query.where(
            Signal.is_active == True,
            Signal.expires_at > datetime.now()
        )
    
    query = query.order_by(desc(Signal.created_at))
    
    result = await db.execute(query)
    signals = result.scalars().all()
    
    return signals
