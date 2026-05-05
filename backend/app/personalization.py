from typing import Dict, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from app.models import User, Trade, UserPreference, Signal
from app.schemas import PersonalizedSuggestion, SignalType, StrategyType
from app.market_data import MarketDataService
from app.strategies import SignalEngine
from app.ai_service import AIService
import json


class PersonalizationEngine:
    """Engine for generating personalized trading suggestions"""
    
    def __init__(self):
        self.market_data_service = MarketDataService()
        self.signal_engine = SignalEngine()
        self.ai_service = AIService()
    
    async def analyze_user_behavior(
        self,
        user_id: int,
        db: AsyncSession
    ) -> Dict:
        """Analyze user trading behavior and patterns"""
        
        # Get user preferences
        result = await db.execute(
            select(UserPreference).where(UserPreference.user_id == user_id)
        )
        preferences = result.scalar_one_or_none()
        
        # Get recent trades (last 30 days)
        thirty_days_ago = datetime.now() - timedelta(days=30)
        result = await db.execute(
            select(Trade).where(
                Trade.user_id == user_id,
                Trade.entry_time >= thirty_days_ago
            ).order_by(desc(Trade.entry_time))
        )
        recent_trades = result.scalars().all()
        
        # Analyze patterns
        behavior = {
            'risk_tolerance': preferences.risk_tolerance if preferences else 'MEDIUM',
            'preferred_strategies': [],
            'favorite_symbols': [],
            'trading_times': {},
            'average_hold_time': 0,
            'win_rate': 0,
            'average_profit': 0,
            'recent_performance': 'neutral'
        }
        
        if preferences:
            behavior['preferred_strategies'] = json.loads(preferences.preferred_strategies) if preferences.preferred_strategies else []
            behavior['favorite_symbols'] = json.loads(preferences.favorite_symbols) if preferences.favorite_symbols else []
        
        if recent_trades:
            # Calculate win rate
            closed_trades = [t for t in recent_trades if t.status == 'CLOSED']
            if closed_trades:
                winning_trades = [t for t in closed_trades if t.profit_loss and t.profit_loss > 0]
                behavior['win_rate'] = len(winning_trades) / len(closed_trades) * 100
                
                # Average profit
                profits = [t.profit_loss for t in closed_trades if t.profit_loss]
                if profits:
                    behavior['average_profit'] = sum(profits) / len(profits)
                
                # Recent performance trend
                recent_pnl = sum([t.profit_loss for t in closed_trades[:10] if t.profit_loss])
                behavior['recent_performance'] = 'positive' if recent_pnl > 0 else 'negative'
                
                # Average hold time
                hold_times = []
                for trade in closed_trades:
                    if trade.exit_time and trade.entry_time:
                        hold_time = (trade.exit_time - trade.entry_time).total_seconds() / 3600
                        hold_times.append(hold_time)
                
                if hold_times:
                    behavior['average_hold_time'] = sum(hold_times) / len(hold_times)
            
            # Most traded symbols
            symbol_counts = {}
            for trade in recent_trades:
                symbol_counts[trade.symbol] = symbol_counts.get(trade.symbol, 0) + 1
            
            if symbol_counts:
                behavior['favorite_symbols'] = sorted(
                    symbol_counts.keys(),
                    key=lambda x: symbol_counts[x],
                    reverse=True
                )[:5]
        
        return behavior
    
    async def generate_suggestions(
        self,
        user_id: int,
        db: AsyncSession,
        limit: int = 5
    ) -> List[PersonalizedSuggestion]:
        """Generate personalized trading suggestions"""
        
        # Analyze user behavior
        behavior = await self.analyze_user_behavior(user_id, db)
        
        suggestions = []
        
        # Get symbols to analyze (user's favorites + watchlist)
        symbols_to_analyze = set(behavior['favorite_symbols'][:3])
        
        # Get user's watchlist
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        if user and user.watchlists:
            for watchlist_item in user.watchlists[:5]:
                symbols_to_analyze.add(watchlist_item.symbol)
        
        # Default symbols if none found
        if not symbols_to_analyze:
            symbols_to_analyze = {'AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN'}
        
        # Analyze each symbol
        for symbol in list(symbols_to_analyze)[:limit]:
            try:
                # Get market data
                market_data = await self.market_data_service.get_market_data(
                    symbol=symbol,
                    timespan="minute",
                    period=7
                )
                
                if market_data.empty:
                    continue
                
                # Generate signals
                signals = await self.signal_engine.generate_signals(symbol, market_data)
                
                if not signals:
                    continue
                
                # Get best signal
                best_signal = self.signal_engine.get_best_signal(signals)
                
                if not best_signal:
                    continue
                
                # Check if signal aligns with user preferences
                strategy = best_signal['strategy']
                preferred_strategies = behavior.get('preferred_strategies', [])
                
                # Boost confidence if strategy matches user preference
                confidence = best_signal['confidence']
                if strategy in preferred_strategies:
                    confidence = min(confidence * 1.1, 1.0)
                
                # Adjust based on risk tolerance
                risk_level = self._calculate_risk_level(best_signal, behavior['risk_tolerance'])
                
                # Skip if risk doesn't match user tolerance
                if not self._risk_matches_tolerance(risk_level, behavior['risk_tolerance']):
                    continue
                
                # Get market context
                market_context = await self.market_data_service.get_market_context(symbol)
                
                # Generate AI reason
                reason = await self.ai_service.generate_personalized_suggestion(
                    user_behavior=behavior,
                    market_data={'signal': best_signal, 'context': market_context}
                )
                
                # Calculate expected return (simplified)
                entry_price = best_signal['entry_price']
                target_price = best_signal.get('target_price', entry_price)
                expected_return = ((target_price - entry_price) / entry_price) * 100
                
                suggestion = PersonalizedSuggestion(
                    symbol=symbol,
                    suggested_action=SignalType(best_signal['signal_type']),
                    confidence=confidence,
                    reason=reason,
                    strategy=StrategyType(strategy),
                    expected_return=expected_return,
                    risk_level=risk_level
                )
                
                suggestions.append(suggestion)
                
            except Exception as e:
                print(f"Error generating suggestion for {symbol}: {e}")
                continue
        
        # Sort by confidence
        suggestions.sort(key=lambda x: x.confidence, reverse=True)
        
        return suggestions[:limit]
    
    def _calculate_risk_level(self, signal: Dict, user_risk_tolerance: str) -> str:
        """Calculate risk level for a signal"""
        confidence = signal.get('confidence', 0)
        
        entry_price = signal.get('entry_price', 0)
        stop_loss = signal.get('stop_loss', 0)
        
        if entry_price == 0:
            return 'MEDIUM'
        
        # Calculate potential loss percentage
        potential_loss_pct = abs((stop_loss - entry_price) / entry_price) * 100
        
        # Determine risk level
        if confidence > 0.8 and potential_loss_pct < 3:
            return 'LOW'
        elif confidence > 0.6 and potential_loss_pct < 5:
            return 'MEDIUM'
        else:
            return 'HIGH'
    
    def _risk_matches_tolerance(self, risk_level: str, user_tolerance: str) -> bool:
        """Check if risk level matches user tolerance"""
        risk_map = {'LOW': 1, 'MEDIUM': 2, 'HIGH': 3}
        
        signal_risk = risk_map.get(risk_level, 2)
        user_risk = risk_map.get(user_tolerance, 2)
        
        # Allow signals at or below user's risk tolerance
        return signal_risk <= user_risk
    
    async def update_user_preferences(
        self,
        user_id: int,
        db: AsyncSession,
        auto_update: bool = True
    ):
        """Automatically update user preferences based on behavior"""
        
        if not auto_update:
            return
        
        behavior = await self.analyze_user_behavior(user_id, db)
        
        # Get or create user preferences
        result = await db.execute(
            select(UserPreference).where(UserPreference.user_id == user_id)
        )
        preferences = result.scalar_one_or_none()
        
        if preferences:
            # Update behavior data
            behavior_data = json.loads(preferences.behavior_data) if preferences.behavior_data else {}
            behavior_data['last_analysis'] = datetime.now().isoformat()
            behavior_data['win_rate'] = behavior['win_rate']
            behavior_data['average_hold_time'] = behavior['average_hold_time']
            
            preferences.behavior_data = json.dumps(behavior_data)
            preferences.updated_at = datetime.now()
            
            await db.commit()
