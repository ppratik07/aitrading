from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List
from datetime import datetime

from app.database import get_db
from app.models import User, Trade
from app.schemas import TradeCreate, TradeUpdate, TradeResponse
from app.auth import get_current_active_user
from app.websocket import manager
from app.ai_service import AIService

router = APIRouter(prefix="/api/trades", tags=["trades"])
ai_service = AIService()


@router.post("", response_model=TradeResponse, status_code=status.HTTP_201_CREATED)
async def create_trade(
    trade: TradeCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new trade"""
    
    db_trade = Trade(
        user_id=current_user.id,
        symbol=trade.symbol,
        action=trade.action,
        quantity=trade.quantity,
        entry_price=trade.entry_price,
        strategy=trade.strategy,
        signal_id=trade.signal_id,
        notes=trade.notes
    )
    
    db.add(db_trade)
    await db.commit()
    await db.refresh(db_trade)
    
    # Send trade alert via WebSocket
    background_tasks.add_task(
        manager.send_trade_alert,
        user_id=current_user.id,
        alert_type="entry",
        trade_data={
            "id": db_trade.id,
            "symbol": db_trade.symbol,
            "action": db_trade.action,
            "quantity": db_trade.quantity,
            "entry_price": db_trade.entry_price
        }
    )
    
    return db_trade


@router.get("", response_model=List[TradeResponse])
async def get_trades(
    skip: int = 0,
    limit: int = 100,
    status_filter: str = None,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's trades"""
    
    query = select(Trade).where(Trade.user_id == current_user.id)
    
    if status_filter:
        query = query.where(Trade.status == status_filter)
    
    query = query.order_by(desc(Trade.entry_time)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    trades = result.scalars().all()
    
    return trades


@router.get("/{trade_id}", response_model=TradeResponse)
async def get_trade(
    trade_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific trade"""
    
    result = await db.execute(
        select(Trade).where(
            Trade.id == trade_id,
            Trade.user_id == current_user.id
        )
    )
    trade = result.scalar_one_or_none()
    
    if not trade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trade not found"
        )
    
    return trade


@router.patch("/{trade_id}", response_model=TradeResponse)
async def update_trade(
    trade_id: int,
    trade_update: TradeUpdate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a trade (e.g., close position)"""
    
    result = await db.execute(
        select(Trade).where(
            Trade.id == trade_id,
            Trade.user_id == current_user.id
        )
    )
    db_trade = result.scalar_one_or_none()
    
    if not db_trade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trade not found"
        )
    
    # Update fields
    if trade_update.exit_price is not None:
        db_trade.exit_price = trade_update.exit_price
        db_trade.exit_time = trade_update.exit_time or datetime.now()
        
        # Calculate P&L
        if db_trade.action == "BUY":
            db_trade.profit_loss = (trade_update.exit_price - db_trade.entry_price) * db_trade.quantity
        else:
            db_trade.profit_loss = (db_trade.entry_price - trade_update.exit_price) * db_trade.quantity
        
        db_trade.profit_loss_percent = (db_trade.profit_loss / (db_trade.entry_price * db_trade.quantity)) * 100
    
    if trade_update.status:
        db_trade.status = trade_update.status
    
    if trade_update.notes:
        db_trade.notes = trade_update.notes
    
    await db.commit()
    await db.refresh(db_trade)
    
    # Send exit alert if trade was closed
    if trade_update.status == "CLOSED":
        background_tasks.add_task(
            manager.send_trade_alert,
            user_id=current_user.id,
            alert_type="exit",
            trade_data={
                "id": db_trade.id,
                "symbol": db_trade.symbol,
                "profit_loss": db_trade.profit_loss,
                "profit_loss_percent": db_trade.profit_loss_percent
            }
        )
        
        # Send journal prompt
        prompts = [
            "How did you feel during this trade?",
            "What did you learn from this trade?",
            "What would you do differently next time?"
        ]
        background_tasks.add_task(
            manager.send_journal_prompt,
            user_id=current_user.id,
            trade_id=db_trade.id,
            prompts=prompts
        )
    
    return db_trade


@router.delete("/{trade_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_trade(
    trade_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a trade"""
    
    result = await db.execute(
        select(Trade).where(
            Trade.id == trade_id,
            Trade.user_id == current_user.id
        )
    )
    db_trade = result.scalar_one_or_none()
    
    if not db_trade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trade not found"
        )
    
    await db.delete(db_trade)
    await db.commit()
    
    return None
