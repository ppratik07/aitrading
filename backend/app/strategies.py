from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


class Strategy(ABC):
    """Base strategy class"""
    
    def __init__(self, symbol: str):
        self.symbol = symbol
        
    @abstractmethod
    async def generate_signal(self, market_data: pd.DataFrame) -> Optional[Dict]:
        """Generate trading signal based on market data"""
        pass
    
    @abstractmethod
    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical indicators"""
        pass


class MomentumStrategy(Strategy):
    """
    Momentum trading strategy
    Generates BUY signals when price shows strong upward momentum
    Generates SELL signals when momentum weakens
    """
    
    def __init__(self, symbol: str, short_window: int = 10, long_window: int = 30, rsi_period: int = 14):
        super().__init__(symbol)
        self.short_window = short_window
        self.long_window = long_window
        self.rsi_period = rsi_period
        
    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate momentum indicators"""
        # Moving averages
        df['SMA_short'] = df['close'].rolling(window=self.short_window).mean()
        df['SMA_long'] = df['close'].rolling(window=self.long_window).mean()
        
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.rsi_period).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # Rate of Change
        df['ROC'] = ((df['close'] - df['close'].shift(self.short_window)) / 
                     df['close'].shift(self.short_window)) * 100
        
        # MACD
        exp1 = df['close'].ewm(span=12, adjust=False).mean()
        exp2 = df['close'].ewm(span=26, adjust=False).mean()
        df['MACD'] = exp1 - exp2
        df['MACD_signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
        
        return df
    
    async def generate_signal(self, market_data: pd.DataFrame) -> Optional[Dict]:
        """Generate momentum-based trading signal"""
        if len(market_data) < self.long_window:
            return None
            
        df = self.calculate_indicators(market_data.copy())
        latest = df.iloc[-1]
        previous = df.iloc[-2]
        
        signal = None
        confidence = 0.0
        rationale = ""
        
        # BUY Signal Conditions
        if (latest['SMA_short'] > latest['SMA_long'] and 
            previous['SMA_short'] <= previous['SMA_long']):
            # Golden cross
            signal = "BUY"
            confidence += 0.3
            rationale = "Golden cross detected (short MA crossed above long MA). "
            
        if latest['RSI'] < 70 and latest['RSI'] > 50:
            # RSI in momentum zone
            if signal == "BUY":
                confidence += 0.2
                rationale += "RSI indicates strong momentum without overbought conditions. "
                
        if latest['MACD'] > latest['MACD_signal'] and previous['MACD'] <= previous['MACD_signal']:
            # MACD bullish crossover
            if signal == "BUY":
                confidence += 0.25
            else:
                signal = "BUY"
                confidence = 0.25
            rationale += "MACD bullish crossover detected. "
            
        if latest['ROC'] > 0 and latest['ROC'] > previous['ROC']:
            # Accelerating upward momentum
            if signal == "BUY":
                confidence += 0.25
                rationale += "Price momentum accelerating upward. "
        
        # SELL Signal Conditions
        if (latest['SMA_short'] < latest['SMA_long'] and 
            previous['SMA_short'] >= previous['SMA_long']):
            # Death cross
            signal = "SELL"
            confidence = 0.3
            rationale = "Death cross detected (short MA crossed below long MA). "
            
        if latest['RSI'] > 70:
            # Overbought
            if signal == "SELL":
                confidence += 0.3
            else:
                signal = "SELL"
                confidence = 0.2
            rationale += "RSI indicates overbought conditions. "
            
        if latest['MACD'] < latest['MACD_signal'] and previous['MACD'] >= previous['MACD_signal']:
            # MACD bearish crossover
            if signal == "SELL":
                confidence += 0.25
            else:
                signal = "SELL"
                confidence = 0.25
            rationale += "MACD bearish crossover detected. "
        
        if signal and confidence >= 0.5:
            # Calculate target and stop loss
            current_price = float(latest['close'])
            atr = self._calculate_atr(df)
            
            if signal == "BUY":
                target_price = current_price + (2 * atr)
                stop_loss = current_price - atr
            else:
                target_price = current_price - (2 * atr)
                stop_loss = current_price + atr
            
            return {
                "signal_type": signal,
                "strategy": "MOMENTUM",
                "entry_price": current_price,
                "target_price": target_price,
                "stop_loss": stop_loss,
                "confidence": min(confidence, 1.0),
                "rationale": rationale.strip(),
                "metadata": {
                    "RSI": float(latest['RSI']),
                    "MACD": float(latest['MACD']),
                    "ROC": float(latest['ROC']),
                    "SMA_short": float(latest['SMA_short']),
                    "SMA_long": float(latest['SMA_long'])
                }
            }
        
        return None
    
    def _calculate_atr(self, df: pd.DataFrame, period: int = 14) -> float:
        """Calculate Average True Range"""
        high = df['high']
        low = df['low']
        close = df['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean().iloc[-1]
        
        return float(atr) if not pd.isna(atr) else 0.0


class MeanReversionStrategy(Strategy):
    """
    Mean reversion trading strategy
    Generates BUY signals when price is oversold
    Generates SELL signals when price is overbought
    """
    
    def __init__(self, symbol: str, bollinger_period: int = 20, bollinger_std: float = 2.0):
        super().__init__(symbol)
        self.bollinger_period = bollinger_period
        self.bollinger_std = bollinger_std
        
    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate mean reversion indicators"""
        # Bollinger Bands
        df['BB_middle'] = df['close'].rolling(window=self.bollinger_period).mean()
        bb_std = df['close'].rolling(window=self.bollinger_period).std()
        df['BB_upper'] = df['BB_middle'] + (bb_std * self.bollinger_std)
        df['BB_lower'] = df['BB_middle'] - (bb_std * self.bollinger_std)
        
        # Calculate distance from bands
        df['BB_position'] = (df['close'] - df['BB_lower']) / (df['BB_upper'] - df['BB_lower'])
        
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # Z-Score (price deviation from mean)
        df['Z_score'] = (df['close'] - df['BB_middle']) / bb_std
        
        # Stochastic Oscillator
        low_min = df['low'].rolling(window=14).min()
        high_max = df['high'].rolling(window=14).max()
        df['Stochastic'] = ((df['close'] - low_min) / (high_max - low_min)) * 100
        
        return df
    
    async def generate_signal(self, market_data: pd.DataFrame) -> Optional[Dict]:
        """Generate mean reversion trading signal"""
        if len(market_data) < self.bollinger_period:
            return None
            
        df = self.calculate_indicators(market_data.copy())
        latest = df.iloc[-1]
        previous = df.iloc[-2]
        
        signal = None
        confidence = 0.0
        rationale = ""
        current_price = float(latest['close'])
        
        # BUY Signal Conditions (Oversold)
        if latest['close'] <= latest['BB_lower']:
            signal = "BUY"
            confidence += 0.35
            rationale = "Price touched lower Bollinger Band (oversold). "
            
        if latest['RSI'] < 30:
            if signal == "BUY":
                confidence += 0.3
            else:
                signal = "BUY"
                confidence = 0.25
            rationale += "RSI indicates oversold conditions. "
            
        if latest['Stochastic'] < 20:
            if signal == "BUY":
                confidence += 0.2
                rationale += "Stochastic oscillator in oversold territory. "
                
        if latest['Z_score'] < -2:
            if signal == "BUY":
                confidence += 0.15
                rationale += "Price significantly below mean (high deviation). "
        
        # Check for reversal signs
        if signal == "BUY" and latest['close'] > previous['close']:
            confidence += 0.1
            rationale += "Price starting to reverse upward. "
        
        # SELL Signal Conditions (Overbought)
        if latest['close'] >= latest['BB_upper']:
            signal = "SELL"
            confidence = 0.35
            rationale = "Price touched upper Bollinger Band (overbought). "
            
        if latest['RSI'] > 70:
            if signal == "SELL":
                confidence += 0.3
            else:
                signal = "SELL"
                confidence = 0.25
            rationale += "RSI indicates overbought conditions. "
            
        if latest['Stochastic'] > 80:
            if signal == "SELL":
                confidence += 0.2
                rationale += "Stochastic oscillator in overbought territory. "
                
        if latest['Z_score'] > 2:
            if signal == "SELL":
                confidence += 0.15
                rationale += "Price significantly above mean (high deviation). "
        
        # Check for reversal signs
        if signal == "SELL" and latest['close'] < previous['close']:
            confidence += 0.1
            rationale += "Price starting to reverse downward. "
        
        if signal and confidence >= 0.5:
            # Calculate target and stop loss
            if signal == "BUY":
                target_price = float(latest['BB_middle'])
                stop_loss = current_price - (current_price - float(latest['BB_lower'])) * 0.5
            else:
                target_price = float(latest['BB_middle'])
                stop_loss = current_price + (float(latest['BB_upper']) - current_price) * 0.5
            
            return {
                "signal_type": signal,
                "strategy": "MEAN_REVERSION",
                "entry_price": current_price,
                "target_price": target_price,
                "stop_loss": stop_loss,
                "confidence": min(confidence, 1.0),
                "rationale": rationale.strip(),
                "metadata": {
                    "RSI": float(latest['RSI']),
                    "BB_position": float(latest['BB_position']),
                    "Z_score": float(latest['Z_score']),
                    "Stochastic": float(latest['Stochastic']),
                    "BB_upper": float(latest['BB_upper']),
                    "BB_lower": float(latest['BB_lower']),
                    "BB_middle": float(latest['BB_middle'])
                }
            }
        
        return None


class SignalEngine:
    """Main signal engine coordinating multiple strategies"""
    
    def __init__(self):
        self.strategies = {}
        
    def add_strategy(self, symbol: str, strategy: Strategy):
        """Add a strategy for a symbol"""
        if symbol not in self.strategies:
            self.strategies[symbol] = []
        self.strategies[symbol].append(strategy)
        
    async def generate_signals(self, symbol: str, market_data: pd.DataFrame) -> List[Dict]:
        """Generate signals from all strategies for a symbol"""
        signals = []
        
        if symbol not in self.strategies:
            # Add default strategies
            self.add_strategy(symbol, MomentumStrategy(symbol))
            self.add_strategy(symbol, MeanReversionStrategy(symbol))
        
        for strategy in self.strategies.get(symbol, []):
            signal = await strategy.generate_signal(market_data)
            if signal:
                signal['symbol'] = symbol
                signals.append(signal)
        
        return signals
    
    def get_best_signal(self, signals: List[Dict]) -> Optional[Dict]:
        """Get the signal with highest confidence"""
        if not signals:
            return None
        return max(signals, key=lambda s: s['confidence'])
