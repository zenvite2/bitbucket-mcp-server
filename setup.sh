#!/bin/bash

# Setup script for Bitbucket MCP Server environment preparation

case "$1" in
    "install")
        echo "Installing dependencies..."
        uv sync
        ;;
    "test")
        echo "Running tests (use ./test.sh for comprehensive testing)..."
        uv run pytest tests/ -v
        ;;
    "test-connection")
        echo "Testing connection..."
        uv run python tests/test_connection.py
        ;;
    *)
        echo "Usage: $0 {install|test|test-connection}"
        echo "Use ./test.sh for comprehensive standalone testing"
        exit 1
        ;;
esac