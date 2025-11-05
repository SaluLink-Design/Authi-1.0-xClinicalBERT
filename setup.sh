#!/bin/bash

# Authi 1.0 Startup Script
echo "Starting Authi 1.0 Application..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8+ to continue."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "Error: Node.js is not installed. Please install Node.js 18+ to continue."
    exit 1
fi

# Install Python dependencies if needed
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt

# Install Node.js dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing Node.js dependencies..."
    npm install
fi

echo ""
echo "=========================================="
echo "Setup complete!"
echo ""
echo "To start the application:"
echo "1. Open a terminal and run: python app.py"
echo "2. Open another terminal and run: npm run dev"
echo ""
echo "Then visit http://localhost:3000 in your browser"
echo "=========================================="

