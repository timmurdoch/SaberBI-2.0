#!/bin/bash

# Saber BI 2.0 - Startup Script

set -e  # Exit on error

echo "=== Saber BI 2.0 Startup ==="
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "ERROR: .env file not found!"
    echo "Please copy .env.example to .env and configure your environment variables."
    echo ""
    echo "  cp .env.example .env"
    echo "  nano .env  # Edit configuration"
    echo ""
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    echo "Virtual environment created."
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing/updating dependencies..."
pip install -r requirements.txt --quiet

echo ""
echo "=== Starting Saber BI 2.0 ==="
echo "API Documentation: http://localhost:8000/docs"
echo "Application: http://localhost:8000/"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the application
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
