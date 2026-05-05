from openai import AsyncOpenAI
from typing import Dict, List, Optional
from app.config import settings
import json


class AIService:
    """Service for AI-powered insights using OpenAI"""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o-mini"  # Using GPT-4 Turbo for better insights
        
    async def generate_market_summary(
        self,
        market_data: Dict,
        news: List[Dict],
        top_movers: Dict
    ) -> Dict:
        """Generate AI-powered market summary"""
        
        # Prepare context for the AI
        context = self._prepare_market_context(market_data, news, top_movers)
        
        prompt = f"""You are an expert financial analyst. Based on the following market data, 
        create a comprehensive market summary for traders.

        Market Context:
        {context}

        Please provide:
        1. A concise market summary (2-3 paragraphs)
        2. Key events and trends
        3. Market sentiment (Bullish/Bearish/Neutral)
        4. Top 3 actionable recommendations for traders

        Format your response as JSON with keys: summary, key_events (list), sentiment, recommendations (list)
        """
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert financial analyst providing market insights."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            print(f"Error generating market summary: {e}")
            return {
                "summary": "Unable to generate market summary at this time.",
                "key_events": [],
                "sentiment": "Neutral",
                "recommendations": []
            }
    
    async def generate_trade_rationale(
        self,
        signal: Dict,
        market_context: Dict
    ) -> str:
        """Generate detailed rationale for a trading signal"""
        
        prompt = f"""As a trading expert, explain the following trading signal in simple terms:

        Signal Details:
        - Symbol: {signal.get('symbol')}
        - Action: {signal.get('signal_type')}
        - Strategy: {signal.get('strategy')}
        - Entry Price: ${signal.get('entry_price')}
        - Target Price: ${signal.get('target_price')}
        - Stop Loss: ${signal.get('stop_loss')}
        - Confidence: {signal.get('confidence') * 100}%
        - Technical Rationale: {signal.get('rationale')}

        Additional Context:
        {self._format_context(market_context)}

        Provide a clear, beginner-friendly explanation of:
        1. Why this trade makes sense
        2. What to watch out for
        3. Risk management considerations

        Keep it concise (3-4 sentences).
        """
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a patient trading mentor explaining signals clearly."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=200
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating rationale: {e}")
            return signal.get('rationale', 'Technical analysis indicates a trading opportunity.')
    
    async def generate_journal_insights(
        self,
        journal_content: str,
        trade_data: Optional[Dict] = None
    ) -> str:
        """Generate AI insights for journal entries"""
        
        trade_context = ""
        if trade_data:
            trade_context = f"""
            Trade Information:
            - Symbol: {trade_data.get('symbol')}
            - Action: {trade_data.get('action')}
            - P&L: ${trade_data.get('profit_loss', 0):.2f} ({trade_data.get('profit_loss_percent', 0):.2f}%)
            - Entry: ${trade_data.get('entry_price')}
            - Exit: ${trade_data.get('exit_price')}
            """
        
        prompt = f"""As a trading coach, provide constructive insights on this trading journal entry:

        Journal Entry:
        {journal_content}
        
        {trade_context}

        Provide brief insights on:
        1. Emotional patterns observed
        2. Decision-making quality
        3. One actionable improvement suggestion

        Keep it supportive and actionable (2-3 sentences).
        """
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a supportive trading coach providing constructive feedback."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=150
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating journal insights: {e}")
            return "Keep reflecting on your trading decisions to improve over time."
    
    async def generate_weekly_summary(
        self,
        trades: List[Dict],
        journal_entries: List[Dict]
    ) -> str:
        """Generate weekly trading summary"""
        
        # Calculate statistics
        total_trades = len(trades)
        winning_trades = sum(1 for t in trades if t.get('profit_loss', 0) > 0)
        total_pnl = sum(t.get('profit_loss', 0) for t in trades)
        
        prompt = f"""As a trading analyst, create a weekly performance summary:

        Trading Statistics:
        - Total Trades: {total_trades}
        - Winning Trades: {winning_trades}
        - Win Rate: {(winning_trades/total_trades*100) if total_trades > 0 else 0:.1f}%
        - Total P&L: ${total_pnl:.2f}

        Journal Entries: {len(journal_entries)} entries recorded

        Provide:
        1. Performance highlights
        2. Areas for improvement
        3. Focus areas for next week

        Keep it motivating and actionable (4-5 sentences).
        """
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an encouraging trading coach reviewing weekly performance."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=250
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating weekly summary: {e}")
            return "Continue tracking your trades and reflecting on your decisions."
    
    async def generate_personalized_suggestion(
        self,
        user_behavior: Dict,
        market_data: Dict
    ) -> str:
        """Generate personalized trading suggestions based on user behavior"""
        
        prompt = f"""Based on a trader's behavior and preferences, suggest personalized trading opportunities:

        User Profile:
        - Risk Tolerance: {user_behavior.get('risk_tolerance')}
        - Preferred Strategies: {', '.join(user_behavior.get('preferred_strategies', []))}
        - Favorite Symbols: {', '.join(user_behavior.get('favorite_symbols', []))}
        - Recent Performance: {user_behavior.get('recent_performance', 'N/A')}

        Market Conditions:
        {self._format_context(market_data)}

        Provide 1-2 personalized suggestions that align with their trading style and current market conditions.
        Be specific and actionable (3-4 sentences).
        """
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a personalized trading advisor."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=200
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating personalized suggestion: {e}")
            return "Monitor your watchlist for opportunities aligned with your trading style."
    
    def _prepare_market_context(
        self,
        market_data: Dict,
        news: List[Dict],
        top_movers: Dict
    ) -> str:
        """Prepare market context for AI"""
        context = []
        
        if market_data:
            context.append(f"Market Data: {json.dumps(market_data, indent=2)}")
        
        if news:
            recent_news = news[:5]  # Top 5 news items
            news_headlines = [n.get('headline', '') for n in recent_news]
            context.append(f"Recent News: {', '.join(news_headlines)}")
        
        if top_movers:
            context.append(f"Top Movers: {json.dumps(top_movers, indent=2)}")
        
        return "\n\n".join(context)
    
    def _format_context(self, context: Dict) -> str:
        """Format context dictionary for prompts"""
        if not context:
            return "No additional context available."
        
        formatted = []
        for key, value in context.items():
            if value:
                formatted.append(f"{key}: {value}")
        
        return "\n".join(formatted) if formatted else "No additional context available."
