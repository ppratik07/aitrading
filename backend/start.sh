#!/bin/bash

# Start the AI Trading Assistant Backend

echo "Starting AI Trading Assistant..."

# Activate virtual environment
source venv/bin/activate

# Check if .env exists
if [ ! -f .env ]; then
    echo "Error: .env file not found!"
    echo "Please copy .env.example to .env and configure it."
    exit 1
fi

# Start the application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
