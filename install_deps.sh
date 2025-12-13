#!/bin/bash
# Install dependencies for scanner_ai

echo "Installing dependencies for scanner_ai..."
echo ""

# Try different methods to install dependencies
if command -v pip3 &> /dev/null; then
    pip3 install -r requirements.txt
elif command -v pip &> /dev/null; then
    pip install -r requirements.txt
elif python3 -m pip --version &> /dev/null; then
    python3 -m pip install -r requirements.txt
else
    echo "ERROR: No pip found. Please install pip first:"
    echo "  sudo apt install python3-pip"
    exit 1
fi

echo ""
echo "Dependencies installed successfully!"
echo "You can now run: python3 main.py --once"
