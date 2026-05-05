from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List
from datetime import datetime, timedelta

from app.database import get_db
from app.models import User, JournalEntry, Trade
from app.schemas import JournalEntryCreate, JournalEntryResponse
from app.auth import get_current_active_user
from app.ai_service import AIService

router = APIRouter(prefix="/api/journal", tags=["journal"])
ai_service = AIService()


@router.post("", response_model=JournalEntryResponse, status_code=status.HTTP_201_CREATED)
async def create_journal_entry(
    journal: JournalEntryCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new journal entry"""
    
    # Get trade data if trade_id provided
    trade_data = None
    if journal.trade_id:
        result = await db.execute(
            select(Trade).where(
                Trade.id == journal.trade_id,
                Trade.user_id == current_user.id
            )
        )
        trade = result.scalar_one_or_none()
        
        if trade:
            trade_data = {
                "symbol": trade.symbol,
                "action": trade.action,
                "profit_loss": trade.profit_loss,
                "profit_loss_percent": trade.profit_loss_percent,
                "entry_price": trade.entry_price,
                "exit_price": trade.exit_price
            }
    
    # Generate AI insights
    ai_insights = await ai_service.generate_journal_insights(
        journal_content=journal.content,
        trade_data=trade_data
    )
    
    # Create journal entry
    db_journal = JournalEntry(
        user_id=current_user.id,
        trade_id=journal.trade_id,
        entry_type=journal.entry_type,
        content=journal.content,
        mood=journal.mood,
        lessons_learned=journal.lessons_learned,
        ai_insights=ai_insights
    )
    
    db.add(db_journal)
    await db.commit()
    await db.refresh(db_journal)
    
    return db_journal


@router.get("", response_model=List[JournalEntryResponse])
async def get_journal_entries(
    skip: int = 0,
    limit: int = 50,
    entry_type: str = None,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's journal entries"""
    
    query = select(JournalEntry).where(JournalEntry.user_id == current_user.id)
    
    if entry_type:
        query = query.where(JournalEntry.entry_type == entry_type)
    
    query = query.order_by(desc(JournalEntry.created_at)).offset(skip).limit(limit)
    
    result = await db.execute(query)
    entries = result.scalars().all()
    
    return entries


@router.get("/weekly-summary")
async def get_weekly_summary(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate weekly trading summary"""
    
    # Get trades from last week
    one_week_ago = datetime.now() - timedelta(days=7)
    
    result = await db.execute(
        select(Trade).where(
            Trade.user_id == current_user.id,
            Trade.entry_time >= one_week_ago
        )
    )
    trades = result.scalars().all()
    
    # Get journal entries from last week
    result = await db.execute(
        select(JournalEntry).where(
            JournalEntry.user_id == current_user.id,
            JournalEntry.created_at >= one_week_ago
        )
    )
    journal_entries = result.scalars().all()
    
    # Convert to dicts
    trades_data = [
        {
            "symbol": t.symbol,
            "action": t.action,
            "profit_loss": t.profit_loss or 0,
            "entry_time": t.entry_time
        }
        for t in trades
    ]
    
    journal_data = [
        {
            "content": j.content,
            "mood": j.mood
        }
        for j in journal_entries
    ]
    
    # Generate AI summary
    summary = await ai_service.generate_weekly_summary(
        trades=trades_data,
        journal_entries=journal_data
    )
    
    # Calculate statistics
    total_trades = len(trades)
    winning_trades = sum(1 for t in trades if t.profit_loss and t.profit_loss > 0)
    total_pnl = sum(t.profit_loss for t in trades if t.profit_loss)
    
    return {
        "summary": summary,
        "statistics": {
            "total_trades": total_trades,
            "winning_trades": winning_trades,
            "losing_trades": total_trades - winning_trades,
            "win_rate": (winning_trades / total_trades * 100) if total_trades > 0 else 0,
            "total_pnl": total_pnl
        },
        "period": {
            "start": one_week_ago.isoformat(),
            "end": datetime.now().isoformat()
        }
    }


@router.get("/{entry_id}", response_model=JournalEntryResponse)
async def get_journal_entry(
    entry_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific journal entry"""
    
    result = await db.execute(
        select(JournalEntry).where(
            JournalEntry.id == entry_id,
            JournalEntry.user_id == current_user.id
        )
    )
    entry = result.scalar_one_or_none()
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Journal entry not found"
        )
    
    return entry
