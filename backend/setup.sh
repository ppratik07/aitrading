#!/bin/bash

# AI Trading Assistant - Setup Script

echo "🚀 Setting up AI Trading Assistant Backend..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Copy environment file
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please update .env with your configuration"
else
    echo ".env file already exists"
fi

# Check PostgreSQL
echo "Checking PostgreSQL..."
if command -v psql &> /dev/null; then
    echo "✅ PostgreSQL is installed"
else
    echo "⚠️  PostgreSQL is not installed. Please install PostgreSQL 14+"
fi

# Check Redis
echo "Checking Redis..."
if command -v redis-cli &> /dev/null; then
    echo "✅ Redis is installed"
    if redis-cli ping &> /dev/null; then
        echo "✅ Redis is running"
    else
        echo "⚠️  Redis is not running. Start with: redis-server"
    fi
else
    echo "⚠️  Redis is not installed. Please install Redis 6+"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Update .env with your API keys and database credentials"
echo "2. Create PostgreSQL database: createdb aitrading"
echo "3. Start Redis: redis-server"
echo "4. Run the application: uvicorn app.main:app --reload"
echo ""
echo "API will be available at: http://localhost:8000"
echo "Documentation at: http://localhost:8000/docs"
