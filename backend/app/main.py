from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import redis.asyncio as redis

from app.config import settings
from app.database import init_db
from app.routers import auth, trades, signals, journal, market, backtest, personalization
from app.websocket import manager
from app.auth import get_current_user
from app.models import User


# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting up...")
    await init_db()
    print("Database initialized")
    
    # Initialize Redis connection
    app.state.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
    print("Redis connected")
    
    yield
    
    # Shutdown
    print("Shutting down...")
    await app.state.redis.close()
    print("Redis connection closed")


# Create FastAPI app
app = FastAPI(
    title="AI Trading Assistant API",
    description="Real-time AI-powered trading signals and analysis platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(auth.router)
app.include_router(trades.router)
app.include_router(signals.router)
app.include_router(journal.router)
app.include_router(market.router)
app.include_router(backtest.router)
app.include_router(personalization.router)


# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    
    # Extract token from query params
    token = websocket.query_params.get("token")
    
    if not token:
        await websocket.close(code=4001, reason="Missing authentication token")
        return
    
    try:
        # Authenticate user
        # Note: We need to create a custom function for WebSocket auth
        # For now, we'll decode the JWT manually
        from jose import jwt, JWTError
        from app.config import settings
        from app.database import AsyncSessionLocal
        from sqlalchemy import select
        
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            user_id = int(payload.get("sub"))
        except (JWTError, ValueError):
            await websocket.close(code=4002, reason="Invalid authentication token")
            return
        
        # Verify user exists
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            
            if not user or not user.is_active:
                await websocket.close(code=4003, reason="User not found or inactive")
                return
        
        # Connect user
        await manager.connect(websocket, user_id)
        
        # Send welcome message
        await manager.send_personal_message({
            "type": "connection",
            "message": "Connected to AI Trading Assistant",
            "user_id": user_id
        }, user_id)
        
        # Keep connection alive and handle messages
        while True:
            try:
                data = await websocket.receive_json()
                
                # Handle different message types
                message_type = data.get("type")
                
                if message_type == "subscribe":
                    symbol = data.get("symbol")
                    if symbol:
                        manager.subscribe_symbol(user_id, symbol)
                        await manager.send_personal_message({
                            "type": "subscription",
                            "message": f"Subscribed to {symbol}",
                            "symbol": symbol
                        }, user_id)
                
                elif message_type == "unsubscribe":
                    symbol = data.get("symbol")
                    if symbol:
                        manager.unsubscribe_symbol(user_id, symbol)
                        await manager.send_personal_message({
                            "type": "subscription",
                            "message": f"Unsubscribed from {symbol}",
                            "symbol": symbol
                        }, user_id)
                
                elif message_type == "ping":
                    await manager.send_personal_message({
                        "type": "pong"
                    }, user_id)
                
            except WebSocketDisconnect:
                break
            except Exception as e:
                print(f"Error processing WebSocket message: {e}")
                break
    
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        manager.disconnect(websocket, user_id)
        print(f"User {user_id} disconnected")


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "AI Trading Assistant API",
        "version": "1.0.0"
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Trading Assistant API",
        "version": "1.0.0",
        "docs": "/docs",
        "websocket": "/ws"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
