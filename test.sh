#!/bin/bash

# Test script to run the actual test files in the tests/ folder

set -e  # Exit on any error

echo "Bitbucket MCP Server - Running Tests"
echo "===================================="

# Check if we're in the correct directory
if [ ! -f "setup.sh" ] || [ ! -d "src" ] || [ ! -d "tests" ]; then
    echo "Error: Not in the Bitbucket MCP Server root directory"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Virtual environment not found. Please run setup.sh first."
    echo "Usage: ./setup.sh install"
    exit 1
fi

echo "Using virtual environment: .venv"
echo "Activating Python environment..."
source .venv/bin/activate

# Check if there are any test files to run
if [ -z "$(ls -A tests/*.py 2>/dev/null)" ]; then
    echo "No test files found in tests/ directory"
    echo "Available test files:"
    ls -la tests/ 2>/dev/null || echo "tests/ directory does not exist"
    exit 1
fi

echo
echo "Running pytest tests from tests/ folder:"
echo "========================================"

# Run the tests using pytest
if command -v uv &>/dev/null; then
    echo "Executing: uv run pytest tests/ -v"
    uv run pytest tests/ -v
else
    echo "uv not found, attempting to run with python directly"
    python -m pytest tests/ -v
fi

echo
echo "===================================="
echo "Test execution completed!"