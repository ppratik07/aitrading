# AI Trading Assistant - Backend

A comprehensive AI-powered trading assistant backend built with FastAPI, providing real-time trading signals, market analysis, journaling, and personalized recommendations.

## Features

- **Real-Time Trading Signals**: Momentum and mean reversion strategies
- **WebSocket Support**: Real-time alerts and notifications
- **AI-Powered Insights**: Market summaries and trade rationale using OpenAI
- **Trading Journal**: Track and analyze your trades with AI insights
- **Backtesting**: Test strategies on historical data
- **Personalized Suggestions**: AI-driven recommendations based on user behavior
- **Secure**: Encrypted storage, JWT authentication, and secure WebSocket connections
- **Market Data Integration**: Polygon.io and Finnhub APIs

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy (async)
- **Cache**: Redis
- **AI**: OpenAI GPT-4
- **Market Data**: Polygon.io, Finnhub
- **Authentication**: JWT with OAuth2
- **WebSockets**: Native FastAPI WebSocket support

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration settings
│   ├── database.py             # Database connection
│   ├── models.py               # SQLAlchemy models
│   ├── schemas.py              # Pydantic schemas
│   ├── auth.py                 # Authentication utilities
│   ├── websocket.py            # WebSocket manager
│   ├── strategies.py           # Trading strategies
│   ├── market_data.py          # Market data services
│   ├── ai_service.py           # OpenAI integration
│   ├── backtesting.py          # Backtesting engine
│   ├── personalization.py      # Personalization engine
│   └── routers/                # API routes
│       ├── auth.py
│       ├── trades.py
│       ├── signals.py
│       ├── journal.py
│       ├── market.py
│       ├── backtest.py
│       └── personalization.py
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### Prerequisites

- Python 3.9+
- PostgreSQL 14+
- Redis 6+

### Installation

1. **Clone the repository**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Set up PostgreSQL**
   ```bash
   # Create database
   createdb aitrading
   ```

6. **Start Redis**
   ```bash
   redis-server
   ```

7. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

## Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Database
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/aitrading

# Redis
REDIS_URL=redis://localhost:6379/0

# API Keys
OPENAI_API_KEY=your_openai_api_key
POLYGON_API_KEY=your_polygon_api_key
FINNHUB_API_KEY=your_finnhub_api_key

# Security
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Encryption
ENCRYPTION_KEY=your_encryption_key_here

# Application
DEBUG=True
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get token
- `GET /api/auth/me` - Get current user info

### Trades
- `POST /api/trades` - Create trade
- `GET /api/trades` - Get user trades
- `GET /api/trades/{id}` - Get specific trade
- `PATCH /api/trades/{id}` - Update trade
- `DELETE /api/trades/{id}` - Delete trade

### Signals
- `GET /api/signals/generate/{symbol}` - Generate signals for symbol
- `GET /api/signals` - Get all signals
- `GET /api/signals/{symbol}` - Get signals for symbol

### Journal
- `POST /api/journal` - Create journal entry
- `GET /api/journal` - Get journal entries
- `GET /api/journal/weekly-summary` - Get weekly summary
- `GET /api/journal/{id}` - Get specific entry

### Market
- `GET /api/market/summary` - Get AI market summary
- `GET /api/market/quote/{symbol}` - Get real-time quote
- `GET /api/market/news/{symbol}` - Get company news
- `GET /api/market/context/{symbol}` - Get market context

### Backtesting
- `POST /api/backtest` - Run backtest
- `GET /api/backtest` - Get backtest results
- `GET /api/backtest/{id}` - Get specific backtest
- `GET /api/backtest/{id}/export` - Export backtest to CSV

### Personalization
- `GET /api/personalization/suggestions` - Get personalized suggestions
- `GET /api/personalization/behavior` - Get behavior analysis
- `GET /api/personalization/preferences` - Get preferences
- `PATCH /api/personalization/preferences` - Update preferences

### WebSocket
- `WS /ws?token={jwt_token}` - WebSocket connection for real-time updates

## WebSocket Messages

### Client to Server
```json
{
  "type": "subscribe",
  "symbol": "AAPL"
}
```

```json
{
  "type": "unsubscribe",
  "symbol": "AAPL"
}
```

### Server to Client
```json
{
  "type": "signal",
  "data": {
    "symbol": "AAPL",
    "signal_type": "BUY",
    "confidence": 0.85
  }
}
```

```json
{
  "type": "trade_alert",
  "alert_type": "entry",
  "trade": {...}
}
```

## Trading Strategies

### Momentum Strategy
- Uses moving averages, RSI, MACD, and ROC
- Generates BUY signals on upward momentum
- Generates SELL signals when momentum weakens

### Mean Reversion Strategy
- Uses Bollinger Bands, RSI, Stochastic, and Z-score
- Generates BUY signals when oversold
- Generates SELL signals when overbought

## Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black app/
isort app/
```

### Type Checking
```bash
mypy app/
```

## Security Features

- JWT-based authentication
- Password hashing with bcrypt
- Encrypted sensitive data storage
- Secure WebSocket connections
- CORS protection
- Rate limiting (recommended to add)

## Deployment

### Docker (Recommended)
```bash
# Coming soon
```

### Manual Deployment
1. Set up production database
2. Configure environment variables
3. Use production WSGI server (e.g., gunicorn)
4. Set up reverse proxy (e.g., Nginx)
5. Configure SSL certificates

## API Keys Setup

### Polygon.io
1. Sign up at https://polygon.io
2. Get API key from dashboard
3. Add to `.env` as `POLYGON_API_KEY`

### Finnhub
1. Sign up at https://finnhub.io
2. Get API key from dashboard
3. Add to `.env` as `FINNHUB_API_KEY`

### OpenAI
1. Sign up at https://openai.com
2. Get API key from dashboard
3. Add to `.env` as `OPENAI_API_KEY`

## Troubleshooting

### Database Connection Issues
- Verify PostgreSQL is running
- Check database credentials in `.env`
- Ensure database exists

### Redis Connection Issues
- Verify Redis is running: `redis-cli ping`
- Check Redis URL in `.env`

### API Key Issues
- Verify all API keys are valid
- Check API key quotas and limits

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License

## Support

For issues and questions, please open an issue on GitHub.
