#!/bin/bash

# Hotel Reservation Assistant - Quick Start Script for macOS/Linux

echo ""
echo "====================================="
echo "  Hotel Reservation Assistant"
echo "====================================="
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "Error: Failed to create virtual environment"
        echo "Make sure Python 3.8+ is installed"
        exit 1
    fi
fi

# Activate venv
source venv/bin/activate

# Install requirements
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt -q
if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies"
    exit 1
fi

# Run setup
echo ""
echo "Setting up environment..."
python setup.py
if [ $? -ne 0 ]; then
    echo "Error: Setup failed"
    exit 1
fi

# Start the app
echo ""
echo "====================================="
echo "Starting server..."
echo "====================================="
echo ""
echo "API will be available at: http://localhost:8000"
echo "Chat UI at: http://localhost:8000/"
echo "API docs at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python main.py
