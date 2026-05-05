import aiohttp
import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from app.config import settings
import asyncio


class PolygonService:
    """Service for fetching data from Polygon.io"""
    
    BASE_URL = "https://api.polygon.io"
    
    def __init__(self):
        self.api_key = settings.POLYGON_API_KEY
        
    async def get_aggregates(
        self,
        symbol: str,
        timespan: str = "minute",
        multiplier: int = 5,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        limit: int = 5000
    ) -> pd.DataFrame:
        """
        Get aggregate bars for a ticker
        timespan: minute, hour, day, week, month, quarter, year
        """
        if not from_date:
            from_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        if not to_date:
            to_date = datetime.now().strftime("%Y-%m-%d")
            
        url = f"{self.BASE_URL}/v2/aggs/ticker/{symbol}/range/{multiplier}/{timespan}/{from_date}/{to_date}"
        params = {
            "apiKey": self.api_key,
            "adjusted": "true",
            "sort": "asc",
            "limit": limit
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get("results"):
                        df = pd.DataFrame(data["results"])
                        df['timestamp'] = pd.to_datetime(df['t'], unit='ms')
                        df = df.rename(columns={
                            'o': 'open',
                            'h': 'high',
                            'l': 'low',
                            'c': 'close',
                            'v': 'volume'
                        })
                        return df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
                    return pd.DataFrame()
                else:
                    error_data = await response.text()
                    raise Exception(f"Polygon API error: {response.status} - {error_data}")
    
    async def get_last_trade(self, symbol: str) -> Optional[Dict]:
        """Get the last trade for a ticker"""
        url = f"{self.BASE_URL}/v2/last/trade/{symbol}"
        params = {"apiKey": self.api_key}
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("results")
                return None
    
    async def get_snapshot(self, symbol: str) -> Optional[Dict]:
        """Get snapshot of a ticker"""
        url = f"{self.BASE_URL}/v2/snapshot/locale/us/markets/stocks/tickers/{symbol}"
        params = {"apiKey": self.api_key}
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("ticker")
                return None


class FinnhubService:
    """Service for fetching data from Finnhub"""
    
    BASE_URL = "https://finnhub.io/api/v1"
    
    def __init__(self):
        self.api_key = settings.FINNHUB_API_KEY
        
    async def get_quote(self, symbol: str) -> Optional[Dict]:
        """Get real-time quote for a symbol"""
        url = f"{self.BASE_URL}/quote"
        params = {
            "symbol": symbol,
            "token": self.api_key
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.json()
                return None
    
    async def get_company_news(
        self,
        symbol: str,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None
    ) -> List[Dict]:
        """Get company news"""
        if not from_date:
            from_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        if not to_date:
            to_date = datetime.now().strftime("%Y-%m-%d")
            
        url = f"{self.BASE_URL}/company-news"
        params = {
            "symbol": symbol,
            "from": from_date,
            "to": to_date,
            "token": self.api_key
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.json()
                return []
    
    async def get_market_news(self, category: str = "general") -> List[Dict]:
        """Get market news"""
        url = f"{self.BASE_URL}/news"
        params = {
            "category": category,
            "token": self.api_key
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.json()
                return []
    
    async def get_recommendation_trends(self, symbol: str) -> List[Dict]:
        """Get analyst recommendations"""
        url = f"{self.BASE_URL}/stock/recommendation"
        params = {
            "symbol": symbol,
            "token": self.api_key
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.json()
                return []
    
    async def get_basic_financials(self, symbol: str) -> Optional[Dict]:
        """Get basic financial metrics"""
        url = f"{self.BASE_URL}/stock/metric"
        params = {
            "symbol": symbol,
            "metric": "all",
            "token": self.api_key
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    return await response.json()
                return None


class MarketDataService:
    """Unified service for market data"""
    
    def __init__(self):
        self.polygon = PolygonService()
        self.finnhub = FinnhubService()
        
    async def get_market_data(
        self,
        symbol: str,
        timespan: str = "minute",
        period: int = 30
    ) -> pd.DataFrame:
        """Get market data for analysis"""
        from_date = (datetime.now() - timedelta(days=period)).strftime("%Y-%m-%d")
        to_date = datetime.now().strftime("%Y-%m-%d")
        
        return await self.polygon.get_aggregates(
            symbol=symbol,
            timespan=timespan,
            from_date=from_date,
            to_date=to_date
        )
    
    async def get_real_time_price(self, symbol: str) -> Optional[float]:
        """Get current price for a symbol"""
        quote = await self.finnhub.get_quote(symbol)
        if quote and 'c' in quote:
            return float(quote['c'])
        return None
    
    async def get_market_context(self, symbol: str) -> Dict:
        """Get comprehensive market context for a symbol"""
        # Fetch data in parallel
        tasks = [
            self.finnhub.get_quote(symbol),
            self.finnhub.get_company_news(symbol),
            self.finnhub.get_recommendation_trends(symbol),
            self.finnhub.get_basic_financials(symbol),
            self.polygon.get_snapshot(symbol)
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return {
            "quote": results[0] if not isinstance(results[0], Exception) else None,
            "news": results[1] if not isinstance(results[1], Exception) else [],
            "recommendations": results[2] if not isinstance(results[2], Exception) else [],
            "financials": results[3] if not isinstance(results[3], Exception) else None,
            "snapshot": results[4] if not isinstance(results[4], Exception) else None
        }
    
    async def get_top_movers(self) -> Dict[str, List[str]]:
        """Get top gaining and losing stocks"""
        # This is a simplified version - in production, you'd want to fetch actual data
        # For now, we'll return a placeholder structure
        return {
            "gainers": [],
            "losers": [],
            "most_active": []
        }
