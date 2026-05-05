from fastapi import WebSocket
from typing import Dict, Set, List
import json
import asyncio
from datetime import datetime


class ConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        # Dictionary of user_id -> set of WebSocket connections
        self.active_connections: Dict[int, Set[WebSocket]] = {}
        # Dictionary of user_id -> subscribed symbols
        self.user_subscriptions: Dict[int, Set[str]] = {}
        
    async def connect(self, websocket: WebSocket, user_id: int):
        """Connect a new WebSocket client"""
        await websocket.accept()
        
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        
        self.active_connections[user_id].add(websocket)
        
        # Initialize subscriptions if not exists
        if user_id not in self.user_subscriptions:
            self.user_subscriptions[user_id] = set()
    
    def disconnect(self, websocket: WebSocket, user_id: int):
        """Disconnect a WebSocket client"""
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            
            # Clean up if no more connections
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
                if user_id in self.user_subscriptions:
                    del self.user_subscriptions[user_id]
    
    def subscribe_symbol(self, user_id: int, symbol: str):
        """Subscribe user to a symbol"""
        if user_id not in self.user_subscriptions:
            self.user_subscriptions[user_id] = set()
        self.user_subscriptions[user_id].add(symbol)
    
    def unsubscribe_symbol(self, user_id: int, symbol: str):
        """Unsubscribe user from a symbol"""
        if user_id in self.user_subscriptions:
            self.user_subscriptions[user_id].discard(symbol)
    
    async def send_personal_message(self, message: dict, user_id: int):
        """Send message to a specific user's connections"""
        if user_id in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    print(f"Error sending message to user {user_id}: {e}")
                    disconnected.add(connection)
            
            # Remove disconnected connections
            for conn in disconnected:
                self.disconnect(conn, user_id)
    
    async def broadcast_signal(self, signal: dict):
        """Broadcast trading signal to all subscribed users"""
        symbol = signal.get("symbol")
        
        for user_id, subscribed_symbols in self.user_subscriptions.items():
            if symbol in subscribed_symbols:
                await self.send_personal_message({
                    "type": "signal",
                    "data": signal,
                    "timestamp": datetime.now().isoformat()
                }, user_id)
    
    async def send_trade_alert(
        self,
        user_id: int,
        alert_type: str,
        trade_data: dict,
        rationale: str = None
    ):
        """Send trade alert to user"""
        message = {
            "type": "trade_alert",
            "alert_type": alert_type,  # "entry", "exit", "stop_loss_hit"
            "trade": trade_data,
            "rationale": rationale,
            "timestamp": datetime.now().isoformat()
        }
        
        await self.send_personal_message(message, user_id)
    
    async def send_market_update(self, market_summary: dict):
        """Send market update to all connected users"""
        message = {
            "type": "market_update",
            "data": market_summary,
            "timestamp": datetime.now().isoformat()
        }
        
        for user_id in self.active_connections.keys():
            await self.send_personal_message(message, user_id)
    
    async def send_journal_prompt(self, user_id: int, trade_id: int, prompts: List[str]):
        """Send journal prompts after a trade"""
        message = {
            "type": "journal_prompt",
            "trade_id": trade_id,
            "prompts": prompts,
            "timestamp": datetime.now().isoformat()
        }
        
        await self.send_personal_message(message, user_id)
    
    async def send_personalized_suggestion(self, user_id: int, suggestion: dict):
        """Send personalized trading suggestion"""
        message = {
            "type": "personalized_suggestion",
            "data": suggestion,
            "timestamp": datetime.now().isoformat()
        }
        
        await self.send_personal_message(message, user_id)
    
    def get_connected_users(self) -> List[int]:
        """Get list of currently connected user IDs"""
        return list(self.active_connections.keys())


# Global connection manager instance
manager = ConnectionManager()
