#!/bin/bash
# Wrapper script to start NIDS with virtual environment

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Activate virtual environment
source "$SCRIPT_DIR/venv/bin/activate"

# Run nids.py with the virtual environment's Python
sudo "$SCRIPT_DIR/venv/bin/python" "$SCRIPT_DIR/nids.py" "$@"
