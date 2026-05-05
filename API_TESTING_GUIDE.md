# API Testing Guide

Quick guide to test the AI Trading Assistant API

## Prerequisites

```bash
# Start the backend
cd backend
./start.sh
```

API will be running at: `http://localhost:8000`

## 1. Register a User

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "trader@example.com",
    "username": "trader123",
    "password": "securePassword123"
  }'
```

Response:
```json
{
  "id": 1,
  "email": "trader@example.com",
  "username": "trader123",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z"
}
```

## 2. Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=trader123&password=securePassword123"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Save this token for subsequent requests!**

## 3. Generate Trading Signals

```bash
TOKEN="your_access_token_here"

curl -X GET "http://localhost:8000/api/signals/generate/AAPL" \
  -H "Authorization: Bearer $TOKEN"
```

Response:
```json
[
  {
    "id": 1,
    "symbol": "AAPL",
    "signal_type": "BUY",
    "strategy": "MOMENTUM",
    "entry_price": 175.50,
    "target_price": 180.00,
    "stop_loss": 172.00,
    "confidence": 0.85,
    "rationale": "Strong upward momentum detected with golden cross...",
    "created_at": "2024-01-15T10:35:00Z",
    "is_active": true,
    "metadata": {
      "RSI": 65.5,
      "MACD": 2.3
    }
  }
]
```

## 4. Create a Trade

```bash
curl -X POST "http://localhost:8000/api/trades" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "AAPL",
    "action": "BUY",
    "quantity": 10,
    "entry_price": 175.50,
    "strategy": "MOMENTUM",
    "signal_id": 1,
    "notes": "Following momentum signal"
  }'
```

Response:
```json
{
  "id": 1,
  "user_id": 1,
  "symbol": "AAPL",
  "action": "BUY",
  "quantity": 10,
  "entry_price": 175.50,
  "exit_price": null,
  "entry_time": "2024-01-15T10:40:00Z",
  "exit_time": null,
  "strategy": "MOMENTUM",
  "profit_loss": null,
  "profit_loss_percent": null,
  "status": "OPEN",
  "notes": "Following momentum signal"
}
```

## 5. Get Market Summary

```bash
curl -X GET "http://localhost:8000/api/market/summary" \
  -H "Authorization: Bearer $TOKEN"
```

## 6. Get Real-Time Quote

```bash
curl -X GET "http://localhost:8000/api/market/quote/AAPL" \
  -H "Authorization: Bearer $TOKEN"
```

Response:
```json
{
  "symbol": "AAPL",
  "current_price": 176.20,
  "change": 0.70,
  "percent_change": 0.40,
  "high": 177.50,
  "low": 174.80,
  "open": 175.50,
  "previous_close": 175.50
}
```

## 7. Close a Trade

```bash
curl -X PATCH "http://localhost:8000/api/trades/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "exit_price": 180.00,
    "status": "CLOSED",
    "notes": "Target reached"
  }'
```

Response:
```json
{
  "id": 1,
  "user_id": 1,
  "symbol": "AAPL",
  "action": "BUY",
  "quantity": 10,
  "entry_price": 175.50,
  "exit_price": 180.00,
  "entry_time": "2024-01-15T10:40:00Z",
  "exit_time": "2024-01-15T14:30:00Z",
  "strategy": "MOMENTUM",
  "profit_loss": 45.00,
  "profit_loss_percent": 2.56,
  "status": "CLOSED",
  "notes": "Target reached"
}
```

## 8. Create Journal Entry

```bash
curl -X POST "http://localhost:8000/api/journal" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "trade_id": 1,
    "entry_type": "TRADE",
    "content": "Great trade! Followed my strategy and hit the target. Felt confident throughout.",
    "mood": "confident",
    "lessons_learned": "Patience pays off. Stuck to my plan."
  }'
```

Response includes AI insights:
```json
{
  "id": 1,
  "user_id": 1,
  "trade_id": 1,
  "entry_type": "TRADE",
  "content": "Great trade! Followed my strategy...",
  "mood": "confident",
  "lessons_learned": "Patience pays off...",
  "ai_insights": "Excellent discipline shown in following your strategy. Your confidence and patience led to a successful outcome. Continue trusting your analysis while remaining open to market changes.",
  "created_at": "2024-01-15T14:35:00Z"
}
```

## 9. Run Backtest

```bash
curl -X POST "http://localhost:8000/api/backtest" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "strategy": "MOMENTUM",
    "symbol": "AAPL",
    "start_date": "2024-01-01T00:00:00Z",
    "end_date": "2024-01-31T23:59:59Z",
    "initial_capital": 10000
  }'
```

Response:
```json
{
  "id": 1,
  "strategy": "MOMENTUM",
  "symbol": "AAPL",
  "start_date": "2024-01-01T00:00:00Z",
  "end_date": "2024-01-31T23:59:59Z",
  "initial_capital": 10000,
  "final_capital": 10850,
  "total_return": 850,
  "total_return_percent": 8.5,
  "total_trades": 15,
  "winning_trades": 10,
  "losing_trades": 5,
  "win_rate": 66.67,
  "max_drawdown": 3.2,
  "sharpe_ratio": 1.85,
  "created_at": "2024-01-15T14:40:00Z"
}
```

## 10. Get Personalized Suggestions

```bash
curl -X GET "http://localhost:8000/api/personalization/suggestions?limit=3" \
  -H "Authorization: Bearer $TOKEN"
```

Response:
```json
[
  {
    "symbol": "MSFT",
    "suggested_action": "BUY",
    "confidence": 0.82,
    "reason": "Based on your preference for momentum strategies and strong track record with tech stocks, MSFT shows excellent momentum indicators...",
    "strategy": "MOMENTUM",
    "expected_return": 3.5,
    "risk_level": "MEDIUM"
  }
]
```

## 11. Get Weekly Summary

```bash
curl -X GET "http://localhost:8000/api/journal/weekly-summary" \
  -H "Authorization: Bearer $TOKEN"
```

Response:
```json
{
  "summary": "Strong week overall! You executed 5 trades with a 80% win rate and net profit of $250. Your discipline in following strategies paid off. Focus on position sizing for next week to maximize gains while managing risk.",
  "statistics": {
    "total_trades": 5,
    "winning_trades": 4,
    "losing_trades": 1,
    "win_rate": 80.0,
    "total_pnl": 250.00
  },
  "period": {
    "start": "2024-01-08T00:00:00Z",
    "end": "2024-01-15T14:45:00Z"
  }
}
```

## WebSocket Connection

### Using JavaScript

```javascript
// Get token from login
const token = "your_jwt_token_here";

// Connect to WebSocket
const ws = new WebSocket(`ws://localhost:8000/ws?token=${token}`);

ws.onopen = () => {
  console.log('Connected to trading signals');
  
  // Subscribe to symbols
  ws.send(JSON.stringify({
    type: 'subscribe',
    symbol: 'AAPL'
  }));
  
  ws.send(JSON.stringify({
    type: 'subscribe',
    symbol: 'TSLA'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  switch(data.type) {
    case 'signal':
      console.log('New Signal:', data.data);
      // Show desktop notification
      showNotification(data.data);
      break;
      
    case 'trade_alert':
      console.log('Trade Alert:', data.alert_type, data.trade);
      break;
      
    case 'market_update':
      console.log('Market Update:', data.data);
      break;
      
    case 'journal_prompt':
      console.log('Journal Prompt:', data.prompts);
      // Show prompts to user
      break;
  }
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('WebSocket connection closed');
};

// Function to show desktop notification
function showNotification(signal) {
  if (Notification.permission === 'granted') {
    new Notification(`${signal.signal_type} Signal: ${signal.symbol}`, {
      body: `${signal.strategy} - Confidence: ${signal.confidence * 100}%\n${signal.rationale}`,
      icon: '/trading-icon.png'
    });
  }
}
```

### Using Python (websockets library)

```python
import asyncio
import websockets
import json

async def connect_to_trading_signals():
    token = "your_jwt_token_here"
    uri = f"ws://localhost:8000/ws?token={token}"
    
    async with websockets.connect(uri) as websocket:
        # Subscribe to symbols
        await websocket.send(json.dumps({
            "type": "subscribe",
            "symbol": "AAPL"
        }))
        
        # Listen for messages
        async for message in websocket:
            data = json.loads(message)
            print(f"Received: {data['type']}")
            
            if data['type'] == 'signal':
                print(f"New Signal: {data['data']}")
            elif data['type'] == 'trade_alert':
                print(f"Trade Alert: {data['alert_type']}")

asyncio.run(connect_to_trading_signals())
```

## Testing with Postman

1. Import the API to Postman using the OpenAPI spec:
   - Visit: `http://localhost:8000/openapi.json`
   - Import to Postman

2. Set up environment variable for token:
   - Create environment variable: `token`
   - Set value after login

3. Use `{{token}}` in Authorization header for authenticated requests

## Testing Checklist

- [ ] User registration
- [ ] User login
- [ ] Get current user info
- [ ] Generate signals for a symbol
- [ ] Get all active signals
- [ ] Create a trade
- [ ] Update/close a trade
- [ ] Get trade history
- [ ] Create journal entry
- [ ] Get weekly summary
- [ ] Get market summary
- [ ] Get real-time quote
- [ ] Get company news
- [ ] Run backtest
- [ ] Export backtest to CSV
- [ ] Get personalized suggestions
- [ ] Update user preferences
- [ ] WebSocket connection
- [ ] WebSocket subscribe/unsubscribe

## Common Issues

### 401 Unauthorized
- Token expired (tokens expire after 30 minutes by default)
- Solution: Login again to get a new token

### 404 Not Found
- Check endpoint URL
- Verify resource exists (e.g., trade_id, backtest_id)

### 500 Internal Server Error
- Check if all services are running (PostgreSQL, Redis)
- Verify API keys in `.env` file
- Check server logs for details

### WebSocket Connection Failed
- Verify token is valid
- Check token is passed in query params: `?token=YOUR_TOKEN`
- Ensure WebSocket endpoint is `/ws` not `/api/ws`

## Performance Testing

### Load Testing with Apache Bench

```bash
# Test endpoint performance
ab -n 1000 -c 10 -H "Authorization: Bearer $TOKEN" \
   http://localhost:8000/api/signals

# WebSocket connections
# Use a tool like 'artillery' or 'k6' for WebSocket load testing
```

### Rate Limiting
Default: No rate limiting (should be added for production)

## Next Steps

1. **Set up monitoring**: Add logging and error tracking
2. **Add tests**: Unit tests and integration tests
3. **Deploy**: Set up production environment
4. **Scale**: Add load balancing and caching
5. **Monitor**: Set up alerts and dashboards

## Support

For issues or questions:
- Check API docs: http://localhost:8000/docs
- Review logs in terminal where server is running
- Open an issue on GitHub
