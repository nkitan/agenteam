#!/bin/bash
set -euo pipefail

# Run script for Multi-Agent AI Orchestration System

# Change to the api_server directory
cd "$(dirname "$0")/api_server" || { echo "Error: Could not change to api_server directory"; exit 1; }

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Creating .env file from sample..."
    cp .env.sample .env
    echo "Please edit the .env file with your API keys before running again."
    echo "Then run this script again."
    exit 1
fi

# Check dependencies
echo "Checking dependencies..."
if python3 check_dependencies.py; then
    echo "Dependencies check passed."
else
    echo "Installing required packages..."
    python3 -m pip install -r requirements.txt
    
    # Check again after installation
    if python3 check_dependencies.py; then
        echo "Dependencies installed successfully."
    else
        echo "Error: Failed to install all required dependencies."
        echo "Please install them manually using: python3 -m pip install -r requirements.txt"
        exit 1
    fi
fi

# Set environment variables for VSCode integration
export USE_VSCODE=true

# Run the application
echo "Starting Multi-Agent AI Orchestration System with VSCode integration enabled..."
cd ..
python3 -m api_server.app
