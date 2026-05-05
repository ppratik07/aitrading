from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.models import User, MarketSummary
from app.schemas import MarketSummaryResponse
from app.auth import get_current_active_user
from app.market_data import MarketDataService
from app.ai_service import AIService
from app.websocket import manager
from datetime import datetime

router = APIRouter(prefix="/api/market", tags=["market"])
market_service = MarketDataService()
ai_service = AIService()


@router.get("/summary", response_model=MarketSummaryResponse)
async def get_market_summary(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get AI-generated market summary"""
    
    # Get market news
    market_news = await market_service.finnhub.get_market_news()
    
    # Get top movers
    top_movers = await market_service.get_top_movers()
    
    # Generate AI summary
    summary_data = await ai_service.generate_market_summary(
        market_data={},
        news=market_news[:10],
        top_movers=top_movers
    )
    
    # Save to database
    db_summary = MarketSummary(
        summary=summary_data.get('summary', ''),
        key_events=summary_data.get('key_events', []),
        market_sentiment=summary_data.get('sentiment', 'Neutral'),
        top_movers=top_movers,
        ai_recommendations='\n'.join(summary_data.get('recommendations', [])),
        summary_date=datetime.now()
    )
    
    db.add(db_summary)
    await db.commit()
    await db.refresh(db_summary)
    
    # Broadcast to connected users
    background_tasks.add_task(
        manager.send_market_update,
        market_summary={
            "summary": db_summary.summary,
            "sentiment": db_summary.market_sentiment,
            "key_events": db_summary.key_events
        }
    )
    
    return db_summary


@router.get("/quote/{symbol}")
async def get_quote(
    symbol: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get real-time quote for a symbol"""
    
    quote = await market_service.finnhub.get_quote(symbol)
    
    if not quote:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quote not found"
        )
    
    return {
        "symbol": symbol,
        "current_price": quote.get('c'),
        "change": quote.get('d'),
        "percent_change": quote.get('dp'),
        "high": quote.get('h'),
        "low": quote.get('l'),
        "open": quote.get('o'),
        "previous_close": quote.get('pc')
    }


@router.get("/news/{symbol}")
async def get_company_news(
    symbol: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get company news"""
    
    news = await market_service.finnhub.get_company_news(symbol)
    
    return {
        "symbol": symbol,
        "news": news[:20]  # Return top 20 news items
    }


@router.get("/context/{symbol}")
async def get_market_context(
    symbol: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get comprehensive market context for a symbol"""
    
    context = await market_service.get_market_context(symbol)
    
    return {
        "symbol": symbol,
        "context": context
    }
