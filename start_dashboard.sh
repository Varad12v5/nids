#!/bin/bash
# Quick start script for NIDS Web Dashboard

echo "=========================================="
echo "Starting NIDS Web Dashboard"
echo "=========================================="
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Activate virtual environment
source "$SCRIPT_DIR/venv/bin/activate"

# Start NIDS with dashboard
echo "Starting NIDS with real-time web dashboard..."
echo ""
echo "Dashboard will be available at:"
echo "  http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop"
echo ""

sudo "$SCRIPT_DIR/venv/bin/python" "$SCRIPT_DIR/nids.py" start --dashboard
