#!/bin/bash
# Generate test traffic to trigger Suricata alerts

echo "=========================================="
echo "NIDS Test Traffic Generator"
echo "=========================================="
echo ""
echo "This script generates network traffic to test NIDS functionality"
echo "WARNING: Some tests may trigger security alerts on your network"
echo ""

read -p "Continue? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    exit 1
fi

echo ""
echo "Generating test traffic..."
echo ""

# Test 1: Normal HTTP traffic
echo "[1/6] Testing normal HTTP traffic..."
curl -s http://www.google.com > /dev/null
echo "✓ HTTP request sent"

# Test 2: HTTPS traffic
echo ""
echo "[2/6] Testing HTTPS traffic..."
curl -s https://www.github.com > /dev/null
echo "✓ HTTPS request sent"

# Test 3: DNS queries
echo ""
echo "[3/6] Testing DNS queries..."
nslookup google.com > /dev/null 2>&1
nslookup github.com > /dev/null 2>&1
echo "✓ DNS queries sent"

# Test 4: ICMP (ping)
echo ""
echo "[4/6] Testing ICMP traffic..."
ping -c 5 8.8.8.8 > /dev/null 2>&1
echo "✓ ICMP packets sent"

# Test 5: Test IDS signature (safe test)
echo ""
echo "[5/6] Testing IDS signature detection..."
curl -s http://testmyids.com > /dev/null 2>&1
echo "✓ IDS test traffic sent"

# Test 6: Multiple connections
echo ""
echo "[6/6] Testing multiple connections..."
for i in {1..5}; do
    curl -s http://example.com > /dev/null 2>&1 &
done
wait
echo "✓ Multiple connections completed"

echo ""
echo "=========================================="
echo "Test traffic generation completed!"
echo "=========================================="
echo ""
echo "Check NIDS for alerts:"
echo "  sudo ./nids.py status"
echo ""
echo "Or view alerts in real-time if monitor is running"
echo ""
