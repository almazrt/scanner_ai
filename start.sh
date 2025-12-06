#!/bin/bash

# Scanner AI Agent Startup Script

echo "Starting Scanner AI Agent..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Run the agent
echo "Starting the agent..."
python main.py

echo "Scanner AI Agent stopped."