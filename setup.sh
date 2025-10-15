#!/bin/bash
# Setup script for Network Intrusion Detection System

set -e

echo "=========================================="
echo "NIDS Setup Script"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "Warning: Some operations may require root privileges"
    echo "Consider running with sudo for full setup"
    echo ""
fi

# Check Python version
echo "[1/6] Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Check if Suricata is installed
echo ""
echo "[2/6] Checking Suricata installation..."
if command -v suricata &> /dev/null; then
    suricata_version=$(suricata --version 2>&1 | head -n 1)
    echo "Suricata found: $suricata_version"
else
    echo "Suricata not found!"
    echo ""
    echo "Please install Suricata:"
    echo "  Ubuntu/Debian: sudo apt-get install suricata"
    echo "  CentOS/RHEL: sudo yum install suricata"
    echo ""
    read -p "Continue without Suricata? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Create virtual environment
echo ""
echo "[3/6] Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created"
else
    echo "Virtual environment already exists"
fi

# Activate virtual environment and install dependencies
echo ""
echo "[4/6] Installing Python dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "Dependencies installed"

# Create necessary directories
echo ""
echo "[5/6] Creating directories..."
mkdir -p output
mkdir -p logs
echo "Directories created"

# Make main script executable
echo ""
echo "[6/6] Setting permissions..."
chmod +x nids.py
echo "Permissions set"

# Check network interfaces
echo ""
echo "=========================================="
echo "Available Network Interfaces:"
echo "=========================================="
if command -v ip &> /dev/null; then
    ip link show | grep -E '^[0-9]+:' | awk '{print $2}' | sed 's/://'
else
    ifconfig -a | grep -E '^[a-z]' | awk '{print $1}' | sed 's/://'
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit config.yaml and set your network interface"
echo "2. Update Suricata rules: sudo suricata-update"
echo "3. Start NIDS: sudo ./nids.py start"
echo ""
echo "For more information, see README.md"
echo ""
