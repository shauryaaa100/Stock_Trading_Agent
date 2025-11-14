#!/bin/bash

# Start Script for ML Trading Strategy Flask App

echo "========================================="
echo "ML Trading Strategy - Flask Application"
echo "========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "e1" ]; then
    echo "⚠️  Virtual environment not found. Creating one..."
    python3 -m venv e1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source e1/bin/activate

# Install/Update dependencies
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Check if data exists
if [ ! -f "data/processed/SPY_processed_data.csv" ]; then
    echo ""
    echo "⚠️  No processed data found!"
    echo "The app will start, but you'll need to collect data first."
    echo ""
fi

# Set environment variables
export FLASK_APP=app.py
export FLASK_ENV=development

# Start Flask app
echo ""
echo "========================================="
echo "🚀 Starting Flask application..."
echo "========================================="
echo ""
echo "📍 Access the app at: http://127.0.0.1:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python app.py
