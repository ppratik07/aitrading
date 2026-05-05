from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List
from datetime import datetime

from app.database import get_db
from app.models import User, BacktestResult
from app.schemas import BacktestRequest, BacktestResponse
from app.auth import get_current_active_user
from app.backtesting import BacktestEngine
import tempfile
import os

router = APIRouter(prefix="/api/backtest", tags=["backtesting"])
backtest_engine = BacktestEngine()


@router.post("", response_model=BacktestResponse, status_code=status.HTTP_201_CREATED)
async def run_backtest(
    backtest_request: BacktestRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Run a backtest for a strategy"""
    
    try:
        # Run backtest
        results = await backtest_engine.run_backtest(
            strategy_type=backtest_request.strategy,
            symbol=backtest_request.symbol,
            start_date=backtest_request.start_date,
            end_date=backtest_request.end_date,
            initial_capital=backtest_request.initial_capital
        )
        
        # Save results to database
        db_backtest = BacktestResult(
            user_id=current_user.id,
            strategy=backtest_request.strategy,
            symbol=backtest_request.symbol,
            start_date=backtest_request.start_date,
            end_date=backtest_request.end_date,
            initial_capital=results['initial_capital'],
            final_capital=results['final_capital'],
            total_return=results['total_return'],
            total_return_percent=results['total_return_percent'],
            total_trades=results['total_trades'],
            winning_trades=results['winning_trades'],
            losing_trades=results['losing_trades'],
            win_rate=results['win_rate'],
            max_drawdown=results['max_drawdown'],
            sharpe_ratio=results['sharpe_ratio'],
            results_data=results
        )
        
        db.add(db_backtest)
        await db.commit()
        await db.refresh(db_backtest)
        
        return db_backtest
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Backtest failed: {str(e)}"
        )


@router.get("", response_model=List[BacktestResponse])
async def get_backtests(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's backtest results"""
    
    result = await db.execute(
        select(BacktestResult)
        .where(BacktestResult.user_id == current_user.id)
        .order_by(desc(BacktestResult.created_at))
        .offset(skip)
        .limit(limit)
    )
    
    backtests = result.scalars().all()
    return backtests


@router.get("/{backtest_id}", response_model=BacktestResponse)
async def get_backtest(
    backtest_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific backtest result"""
    
    result = await db.execute(
        select(BacktestResult).where(
            BacktestResult.id == backtest_id,
            BacktestResult.user_id == current_user.id
        )
    )
    
    backtest = result.scalar_one_or_none()
    
    if not backtest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Backtest not found"
        )
    
    return backtest


@router.get("/{backtest_id}/export")
async def export_backtest(
    backtest_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Export backtest results to CSV"""
    
    result = await db.execute(
        select(BacktestResult).where(
            BacktestResult.id == backtest_id,
            BacktestResult.user_id == current_user.id
        )
    )
    
    backtest = result.scalar_one_or_none()
    
    if not backtest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Backtest not found"
        )
    
    # Export to temporary CSV file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.csv', mode='w')
    filename = backtest_engine.export_to_csv(backtest.results_data, temp_file.name)
    
    # Read file content
    with open(filename, 'r') as f:
        csv_content = f.read()
    
    # Clean up
    os.unlink(filename)
    
    return {
        "filename": f"backtest_{backtest_id}_{datetime.now().strftime('%Y%m%d')}.csv",
        "content": csv_content
    }
