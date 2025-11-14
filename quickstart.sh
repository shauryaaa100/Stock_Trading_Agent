#!/bin/bash

# Quick Start Guide for ML Trading Strategy Flask App

echo "=============================================="
echo "ML Trading Strategy - Quick Start Guide"
echo "=============================================="
echo ""

# Step 1: Install dependencies
echo "Step 1: Installing dependencies..."
source e1/bin/activate
pip install -q -r requirements.txt

# Step 2: Check if data exists
if [ -f "data/processed/SPY_processed_data.csv" ]; then
    echo "✓ Data already exists"
else
    echo "⚠️  No data found. You'll need to collect data first."
fi

# Step 3: Start the app
echo ""
echo "=============================================="
echo "Starting Flask Application"
echo "=============================================="
echo ""
echo "Access the app at:"
echo "  Local: http://127.0.0.1:5000"
echo "  Network: http://172.19.7.240:5000"
echo ""
echo "Available Pages:"
echo "  • Home:        http://127.0.0.1:5000/"
echo "  • Dashboard:   http://127.0.0.1:5000/dashboard"
echo "  • Data:        http://127.0.0.1:5000/data"
echo "  • Train:       http://127.0.0.1:5000/train"
echo "  • Predict:     http://127.0.0.1:5000/predict"
echo ""
echo "Press Ctrl+C to stop"
echo "=============================================="
echo ""

python app.py
