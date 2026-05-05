# AI Trading Assistant - Project Overview

## MVP Features Completed

### ✅ 1. Signal Engine with Trading Strategies
**Location**: `app/strategies.py`

Implemented two professional trading strategies:

#### Momentum Strategy
- **Indicators**: Moving Averages (SMA), RSI, MACD, Rate of Change (ROC)
- **Buy Signals**: Golden cross, strong momentum, MACD bullish crossover
- **Sell Signals**: Death cross, overbought conditions, MACD bearish crossover
- **Risk Management**: Automatic stop-loss and target price calculation using ATR

#### Mean Reversion Strategy
- **Indicators**: Bollinger Bands, RSI, Stochastic Oscillator, Z-Score
- **Buy Signals**: Price at lower Bollinger Band, oversold RSI/Stochastic
- **Sell Signals**: Price at upper Bollinger Band, overbought conditions
- **Target**: Reversion to mean (middle Bollinger Band)

### ✅ 2. Real-Time Trade Alerts
**Location**: `app/websocket.py`, `app/main.py`

- WebSocket connection manager for persistent real-time connections
- Alert types:
  - **Entry alerts**: When trade is opened
  - **Exit alerts**: When trade is closed with P&L
  - **Stop-loss alerts**: When stop-loss is hit
  - **Signal broadcasts**: New trading signals to subscribed users
- Desktop notification support via WebSocket messages

### ✅ 3. AI-Generated Market Summaries
**Location**: `app/ai_service.py`

OpenAI GPT-4 integration for:
- **Market Summaries**: Daily/real-time market overview with sentiment analysis
- **Trade Rationale**: Clear explanations of why signals were generated
- **Journal Insights**: AI coaching on trading decisions
- **Weekly Summaries**: Performance review and improvement suggestions
- **Personalized Suggestions**: Context-aware trading recommendations

### ✅ 4. Journaling Feature
**Location**: `app/routers/journal.py`, `app/models.py`

- **Post-Trade Prompts**: Automatic prompts after closing trades
  - "How did you feel during this trade?"
  - "What did you learn from this trade?"
  - "What would you do differently next time?"
- **AI Insights**: Automated analysis of journal entries
- **Weekly Summaries**: AI-generated performance reviews
- **Mood Tracking**: Emotional state correlation with performance
- **Lessons Learned**: Structured learning from experiences

### ✅ 5. Basic Backtesting
**Location**: `app/backtesting.py`, `app/routers/backtest.py`

- **Strategy Testing**: Test momentum and mean reversion strategies on historical data
- **Manual Input**: Configure backtest parameters (date range, symbol, capital)
- **Comprehensive Metrics**:
  - Total return and return percentage
  - Win rate and profit factor
  - Maximum drawdown
  - Sharpe ratio
  - Trade-by-trade analysis
- **CSV Export**: Download backtest results for further analysis
- **Visual Data**: Equity curve tracking

### ✅ 6. Personalized Trade Suggestions
**Location**: `app/personalization.py`, `app/routers/personalization.py`

- **Behavior Analysis**: Tracks user trading patterns
  - Preferred strategies
  - Favorite symbols
  - Risk tolerance
  - Average hold time
  - Win rate trends
- **Smart Suggestions**: AI-powered recommendations based on:
  - User's trading history
  - Risk profile
  - Current market conditions
  - Symbol preferences
- **Risk Matching**: Only shows trades matching user's risk tolerance
- **Confidence Scoring**: Prioritizes high-confidence opportunities

### ✅ 7. Encrypted Storage and Communication
**Location**: `app/auth.py`, `app/database.py`

- **JWT Authentication**: Secure token-based auth with expiration
- **Password Hashing**: Bcrypt for secure password storage
- **Data Encryption**: Fernet encryption for sensitive data
- **Secure WebSockets**: Token-authenticated WebSocket connections
- **Database Security**: Async PostgreSQL with parameterized queries
- **CORS Protection**: Configurable cross-origin request handling

---

## Architecture

### Database Schema
**Location**: `app/models.py`

```
Users
├── Trades (one-to-many)
├── JournalEntries (one-to-many)
├── Watchlists (one-to-many)
└── UserPreferences (one-to-one)

Signals
└── Trades (one-to-many)

BacktestResults (per user)
MarketSummaries (global)
```

### API Structure

#### Authentication Endpoints
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - Login with JWT token
- `GET /api/auth/me` - Get current user info

#### Trading Endpoints
- `POST /api/trades` - Open new trade
- `PATCH /api/trades/{id}` - Close/update trade
- `GET /api/trades` - List user trades

#### Signal Endpoints
- `GET /api/signals/generate/{symbol}` - Generate real-time signals
- `GET /api/signals` - List active signals
- `GET /api/signals/{symbol}` - Get signals for specific symbol

#### Journal Endpoints
- `POST /api/journal` - Create journal entry with AI insights
- `GET /api/journal/weekly-summary` - AI-generated weekly review

#### Market Data Endpoints
- `GET /api/market/summary` - AI market summary
- `GET /api/market/quote/{symbol}` - Real-time price
- `GET /api/market/news/{symbol}` - Company news

#### Backtesting Endpoints
- `POST /api/backtest` - Run backtest
- `GET /api/backtest/{id}/export` - Export results to CSV

#### Personalization Endpoints
- `GET /api/personalization/suggestions` - Get personalized trade ideas
- `GET /api/personalization/behavior` - User behavior analysis
- `PATCH /api/personalization/preferences` - Update preferences

### WebSocket Flow

```
Client connects → Authentication → Subscribe to symbols
                                          ↓
Server monitors market → Generates signals → Broadcasts to subscribers
                                          ↓
User executes trade → Entry alert → Trade tracking → Exit alert → Journal prompt
```

### Data Flow

1. **Market Data**: Polygon.io & Finnhub → Market Data Service
2. **Signal Generation**: Market Data → Strategy Engine → Signals
3. **AI Enhancement**: Signals + Context → OpenAI → Enhanced Rationale
4. **Real-time Delivery**: Signals → WebSocket Manager → Connected Users
5. **Trade Tracking**: User Actions → Database → Analytics
6. **Personalization**: User History → Behavior Analysis → Personalized Suggestions

---

## Technology Stack

### Core Framework
- **FastAPI**: Modern async Python web framework
- **Uvicorn**: ASGI server for async operations
- **SQLAlchemy**: Async ORM for database operations
- **Pydantic**: Data validation and settings management

### Data & Storage
- **PostgreSQL**: Primary database (async with asyncpg)
- **Redis**: Caching and session management
- **Pandas**: Data manipulation for technical analysis
- **NumPy**: Numerical computations

### External Services
- **OpenAI GPT-4**: AI-powered insights and analysis
- **Polygon.io**: Historical and real-time market data
- **Finnhub**: Market news, quotes, and fundamental data

### Security
- **python-jose**: JWT token generation and validation
- **passlib**: Password hashing with bcrypt
- **cryptography**: Encryption for sensitive data

### Communication
- **WebSockets**: Real-time bidirectional communication
- **aiohttp**: Async HTTP client for API calls

---

## Key Features Explained

### 1. Signal Generation Process

```python
Market Data (OHLCV) 
    ↓
Technical Indicators (RSI, MACD, Bollinger Bands, etc.)
    ↓
Strategy Logic (Momentum or Mean Reversion)
    ↓
Signal with Confidence Score
    ↓
AI-Enhanced Rationale (OpenAI)
    ↓
Real-time Broadcast (WebSocket)
```

### 2. Backtesting Engine

- Simulates trading with historical data
- Respects stop-loss and target prices
- Calculates realistic metrics (slippage can be added)
- Tracks equity curve over time
- Exports detailed results to CSV

### 3. Personalization Engine

Learns from user behavior:
- **Win Rate Tracking**: Identifies what works for the user
- **Strategy Preference**: Recommends based on past performance
- **Risk Profiling**: Matches suggestions to risk tolerance
- **Symbol Analysis**: Focuses on user's watchlist
- **Timing Patterns**: Considers user's active trading hours

### 4. AI Integration Points

1. **Market Summaries**: Daily overview with sentiment
2. **Signal Rationale**: Human-readable trade explanations
3. **Journal Insights**: Constructive feedback on decisions
4. **Weekly Reviews**: Performance analysis and coaching
5. **Personalized Advice**: Context-aware suggestions

---

## Security Implementation

### Authentication Flow
```
User credentials → Password hash verification → JWT token generation
                                                      ↓
Token in request header → JWT validation → User identification → Request processing
```

### Data Protection
- Passwords: Bcrypt hashing (never stored in plain text)
- Sensitive data: Fernet encryption at rest
- API keys: Environment variables, never committed
- Database: Parameterized queries prevent SQL injection
- WebSocket: Token-based authentication required

---

## Performance Considerations

### Async Operations
All I/O operations are async:
- Database queries
- API calls to market data providers
- OpenAI API calls
- Redis operations

### Caching Strategy (Redis)
- Market quotes (5-minute cache)
- User sessions
- Signal metadata

### Database Optimization
- Indexed columns: user_id, symbol, created_at
- Async connection pooling
- Efficient query patterns

---

## Getting Started

### Quick Start
```bash
# 1. Setup
./setup.sh

# 2. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 3. Start services
# Start PostgreSQL
# Start Redis

# 4. Run application
./start.sh
```

### API Documentation
Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### WebSocket Testing
```javascript
const ws = new WebSocket('ws://localhost:8000/ws?token=YOUR_JWT_TOKEN');

ws.onopen = () => {
  // Subscribe to symbol
  ws.send(JSON.stringify({
    type: 'subscribe',
    symbol: 'AAPL'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};
```

---

## Next Steps for Production

### Required Enhancements
1. **Rate Limiting**: Add rate limiting middleware
2. **Monitoring**: Implement logging and error tracking (e.g., Sentry)
3. **Testing**: Add unit and integration tests
4. **Docker**: Containerize the application
5. **CI/CD**: Set up automated deployment pipeline
6. **Database Migrations**: Use Alembic for schema changes
7. **API Versioning**: Implement versioning strategy
8. **WebSocket Scaling**: Use Redis pub/sub for multi-instance WebSocket

### Optional Enhancements
1. **More Strategies**: Implement additional trading strategies
2. **Machine Learning**: Add ML-based signal generation
3. **Paper Trading**: Simulate trading without real money
4. **Notifications**: Email/SMS alerts in addition to WebSocket
5. **Social Features**: Share trades, follow other traders
6. **Advanced Analytics**: More detailed performance metrics
7. **Mobile App Support**: REST API is ready, need mobile client

---

## Troubleshooting

### Common Issues

1. **Database connection failed**
   - Check PostgreSQL is running: `pg_isready`
   - Verify credentials in `.env`
   - Ensure database exists: `psql -l`

2. **Redis connection failed**
   - Check Redis is running: `redis-cli ping`
   - Verify REDIS_URL in `.env`

3. **API key errors**
   - Verify all API keys are valid
   - Check API key quotas/limits
   - Ensure keys are in `.env` file

4. **WebSocket connection closed**
   - Verify JWT token is valid
   - Check token is passed in query params
   - Ensure user is active

---

## File Structure Reference

```
backend/
├── app/
│   ├── main.py              # FastAPI app, WebSocket endpoint
│   ├── config.py            # Settings and environment variables
│   ├── database.py          # Database connection and session
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── auth.py              # Authentication and encryption
│   ├── websocket.py         # WebSocket connection manager
│   ├── strategies.py        # Trading strategies
│   ├── market_data.py       # Polygon & Finnhub integration
│   ├── ai_service.py        # OpenAI integration
│   ├── backtesting.py       # Backtesting engine
│   ├── personalization.py   # Personalization engine
│   └── routers/             # API route handlers
│       ├── auth.py          # Auth endpoints
│       ├── trades.py        # Trade endpoints
│       ├── signals.py       # Signal endpoints
│       ├── journal.py       # Journal endpoints
│       ├── market.py        # Market data endpoints
│       ├── backtest.py      # Backtesting endpoints
│       └── personalization.py
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
├── .gitignore              # Git ignore rules
├── setup.sh                # Setup script
├── start.sh                # Start script
└── README.md               # Documentation
```

---

## Support & Resources

- **API Documentation**: http://localhost:8000/docs
- **Project Repository**: (Add your GitHub link)
- **Issues**: (Add your GitHub issues link)

---

## License

MIT License - Feel free to use this for your trading projects!

---

## Acknowledgments

Built with:
- FastAPI framework
- OpenAI GPT-4
- Polygon.io market data
- Finnhub market data

**Happy Trading! 🚀📈**
