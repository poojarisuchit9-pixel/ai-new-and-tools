#!/bin/bash

# AI Tech Daily Companion MCP Server Launcher
# This script sets up the environment and runs the MCP server

set -e  # Exit on error

echo "=========================================="
echo "AI Tech Daily Companion MCP Server"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
PYTHON_CMD=""
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
    PYTHON_CMD="python"
else
    echo "Error: Python not found. Please install Python 3.10 or higher."
    exit 1
fi

echo "Found Python $PYTHON_VERSION"

# Check if Python version is 3.10 or higher
REQUIRED_VERSION="3.10"
if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "Error: Python 3.10 or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

echo "Python version check passed ✓"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating one..."
    $PYTHON_CMD -m venv venv
    echo "Virtual environment created ✓"
fi

# Activate virtual environment
echo "Activating virtual environment..."
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
elif [ -f "venv/Scripts/activate" ]; then
    source venv/Scripts/activate
else
    echo "Error: Could not find virtual environment activation script"
    exit 1
fi

echo "Virtual environment activated ✓"
echo ""

# Install/upgrade dependencies
echo "Checking dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo "Dependencies installed ✓"
echo ""

# Create data directories if they don't exist
echo "Setting up data directories..."
mkdir -p data/news
mkdir -p data/tool_queries

echo "Data directories ready ✓"
echo ""

# Run the MCP server
echo "=========================================="
echo "Starting MCP Server..."
echo "=========================================="
echo ""
echo "Server is running and listening for MCP connections via stdio."
echo "Press Ctrl+C to stop the server."
echo ""

# Run the server
$PYTHON_CMD -m mcp_server.server

# Cleanup on exit
echo ""
echo "Server stopped."
echo "Thank you for using AI Tech Daily Companion!"
