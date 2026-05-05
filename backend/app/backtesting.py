import pandas as pd
import numpy as np
from typing import Dict, List
from datetime import datetime
from app.strategies import MomentumStrategy, MeanReversionStrategy, StrategyType
from app.market_data import MarketDataService


class BacktestEngine:
    """Backtesting engine for trading strategies"""
    
    def __init__(self):
        self.market_data_service = MarketDataService()
    
    async def run_backtest(
        self,
        strategy_type: str,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        initial_capital: float = 10000.0
    ) -> Dict:
        """Run backtest for a strategy"""
        
        # Fetch historical data
        days_diff = (end_date - start_date).days
        market_data = await self.market_data_service.get_market_data(
            symbol=symbol,
            timespan="day",
            period=days_diff
        )
        
        if market_data.empty:
            raise ValueError("No market data available for the specified period")
        
        # Initialize strategy
        if strategy_type == "MOMENTUM":
            strategy = MomentumStrategy(symbol)
        elif strategy_type == "MEAN_REVERSION":
            strategy = MeanReversionStrategy(symbol)
        else:
            raise ValueError(f"Unknown strategy type: {strategy_type}")
        
        # Run simulation
        results = await self._simulate_trading(
            strategy=strategy,
            market_data=market_data,
            initial_capital=initial_capital
        )
        
        return results
    
    async def _simulate_trading(
        self,
        strategy,
        market_data: pd.DataFrame,
        initial_capital: float
    ) -> Dict:
        """Simulate trading with a strategy"""
        
        capital = initial_capital
        position = 0  # Number of shares held
        trades = []
        equity_curve = [initial_capital]
        
        for i in range(len(market_data)):
            # Get data up to current point
            current_data = market_data.iloc[:i+1]
            
            if len(current_data) < 30:  # Need minimum data for indicators
                equity_curve.append(capital)
                continue
            
            # Generate signal
            signal = await strategy.generate_signal(current_data)
            current_price = float(current_data.iloc[-1]['close'])
            
            if signal:
                if signal['signal_type'] == 'BUY' and position == 0:
                    # Enter long position
                    shares = int(capital * 0.95 / current_price)  # Use 95% of capital
                    if shares > 0:
                        position = shares
                        entry_price = current_price
                        entry_time = current_data.iloc[-1]['timestamp']
                        capital -= shares * current_price
                        
                        trades.append({
                            'type': 'BUY',
                            'price': entry_price,
                            'shares': shares,
                            'time': entry_time,
                            'signal': signal
                        })
                
                elif signal['signal_type'] == 'SELL' and position > 0:
                    # Exit position
                    exit_price = current_price
                    exit_time = current_data.iloc[-1]['timestamp']
                    capital += position * exit_price
                    
                    # Calculate P&L
                    entry_trade = [t for t in trades if t['type'] == 'BUY'][-1]
                    profit_loss = (exit_price - entry_trade['price']) * position
                    profit_loss_percent = (profit_loss / (entry_trade['price'] * position)) * 100
                    
                    trades.append({
                        'type': 'SELL',
                        'price': exit_price,
                        'shares': position,
                        'time': exit_time,
                        'profit_loss': profit_loss,
                        'profit_loss_percent': profit_loss_percent
                    })
                    
                    position = 0
            
            # Check stop loss and target
            if position > 0:
                entry_trade = [t for t in trades if t['type'] == 'BUY'][-1]
                signal_data = entry_trade.get('signal', {})
                stop_loss = signal_data.get('stop_loss')
                target_price = signal_data.get('target_price')
                
                # Stop loss hit
                if stop_loss and current_price <= stop_loss:
                    capital += position * current_price
                    profit_loss = (current_price - entry_trade['price']) * position
                    
                    trades.append({
                        'type': 'SELL',
                        'price': current_price,
                        'shares': position,
                        'time': current_data.iloc[-1]['timestamp'],
                        'profit_loss': profit_loss,
                        'profit_loss_percent': (profit_loss / (entry_trade['price'] * position)) * 100,
                        'reason': 'STOP_LOSS'
                    })
                    position = 0
                
                # Target hit
                elif target_price and current_price >= target_price:
                    capital += position * current_price
                    profit_loss = (current_price - entry_trade['price']) * position
                    
                    trades.append({
                        'type': 'SELL',
                        'price': current_price,
                        'shares': position,
                        'time': current_data.iloc[-1]['timestamp'],
                        'profit_loss': profit_loss,
                        'profit_loss_percent': (profit_loss / (entry_trade['price'] * position)) * 100,
                        'reason': 'TARGET_HIT'
                    })
                    position = 0
            
            # Calculate current equity
            current_equity = capital + (position * current_price if position > 0 else 0)
            equity_curve.append(current_equity)
        
        # Close any open position at the end
        if position > 0:
            final_price = float(market_data.iloc[-1]['close'])
            capital += position * final_price
            entry_trade = [t for t in trades if t['type'] == 'BUY'][-1]
            profit_loss = (final_price - entry_trade['price']) * position
            
            trades.append({
                'type': 'SELL',
                'price': final_price,
                'shares': position,
                'time': market_data.iloc[-1]['timestamp'],
                'profit_loss': profit_loss,
                'profit_loss_percent': (profit_loss / (entry_trade['price'] * position)) * 100,
                'reason': 'END_OF_PERIOD'
            })
        
        # Calculate metrics
        final_capital = capital
        total_return = final_capital - initial_capital
        total_return_percent = (total_return / initial_capital) * 100
        
        sell_trades = [t for t in trades if t['type'] == 'SELL']
        total_trades = len(sell_trades)
        winning_trades = len([t for t in sell_trades if t.get('profit_loss', 0) > 0])
        losing_trades = total_trades - winning_trades
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        # Calculate max drawdown
        max_drawdown = self._calculate_max_drawdown(equity_curve)
        
        # Calculate Sharpe ratio (simplified)
        sharpe_ratio = self._calculate_sharpe_ratio(equity_curve)
        
        return {
            'initial_capital': initial_capital,
            'final_capital': final_capital,
            'total_return': total_return,
            'total_return_percent': total_return_percent,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'equity_curve': equity_curve,
            'trades': trades
        }
    
    def _calculate_max_drawdown(self, equity_curve: List[float]) -> float:
        """Calculate maximum drawdown"""
        max_dd = 0
        peak = equity_curve[0]
        
        for value in equity_curve:
            if value > peak:
                peak = value
            dd = (peak - value) / peak * 100
            if dd > max_dd:
                max_dd = dd
        
        return max_dd
    
    def _calculate_sharpe_ratio(self, equity_curve: List[float], risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio"""
        if len(equity_curve) < 2:
            return 0.0
        
        returns = pd.Series(equity_curve).pct_change().dropna()
        
        if len(returns) == 0 or returns.std() == 0:
            return 0.0
        
        excess_returns = returns - (risk_free_rate / 252)  # Daily risk-free rate
        sharpe = np.sqrt(252) * excess_returns.mean() / returns.std()
        
        return float(sharpe)
    
    def export_to_csv(self, results: Dict, filename: str):
        """Export backtest results to CSV"""
        trades_df = pd.DataFrame(results['trades'])
        trades_df.to_csv(filename, index=False)
        
        return filename
