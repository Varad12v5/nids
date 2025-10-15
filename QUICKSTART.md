# Quick Start Guide

Get your Network Intrusion Detection System up and running in minutes!

## Prerequisites Check

```bash
# Check Python version (need 3.8+)
python3 --version

# Check if Suricata is installed
suricata --version

# Check network interfaces
ip link show
```

## Installation (5 minutes)

### Step 1: Run Setup Script

```bash
cd /home/varad/nids
./setup.sh
```

### Step 2: Configure Network Interface

```bash
# Edit config.yaml
nano config.yaml

# Change this line to your network interface:
# interface: "eth0"  # Replace with your interface name
```

### Step 3: Update Suricata Rules

```bash
sudo suricata-update
```

## Usage

### Start NIDS

```bash
# Start with console output
sudo ./nids.py start

# Or start with web dashboard
sudo ./nids.py start --dashboard
```

### Check Status

```bash
sudo ./nids.py status
```

### Generate Test Traffic

```bash
# In another terminal
cd examples
./generate_test_traffic.sh
```

### View Alerts

Alerts will appear in:
- **Console**: Real-time colored output
- **File**: `output/alerts.log`
- **Database**: `nids_alerts.db`
- **Web API**: `http://localhost:5000/api/alerts`

### Stop NIDS

```bash
sudo ./nids.py stop
```

## Common Commands

```bash
# View recent alerts
sudo ./nids.py status

# Start only traffic monitor (use existing Suricata)
sudo ./nids.py monitor

# Start only web dashboard
./nids.py dashboard

# Run tests
python test_nids.py
```

## Web API Quick Reference

Once dashboard is running (`sudo ./nids.py start --dashboard`):

```bash
# Get system status
curl http://localhost:5000/api/status

# Get recent alerts
curl http://localhost:5000/api/alerts?limit=10

# Get high severity alerts
curl http://localhost:5000/api/alerts?severity=1

# Get statistics
curl http://localhost:5000/api/statistics

# Export alerts
curl -X POST http://localhost:5000/api/export/alerts \
  -H "Content-Type: application/json" \
  -d '{"limit": 1000}'
```

## Troubleshooting

### "Permission denied"
```bash
# Run with sudo
sudo ./nids.py start
```

### "Suricata not found"
```bash
# Install Suricata
sudo apt-get install suricata  # Ubuntu/Debian
sudo yum install suricata      # CentOS/RHEL
```

### "No alerts appearing"
```bash
# 1. Check if Suricata is running
sudo ./nids.py status

# 2. Verify network interface
ip link show

# 3. Update config.yaml with correct interface
nano config.yaml

# 4. Generate test traffic
cd examples && ./generate_test_traffic.sh
```

### "EVE log not found"
```bash
# Create log directory
sudo mkdir -p /var/log/suricata
sudo chmod 755 /var/log/suricata

# Restart NIDS
sudo ./nids.py stop
sudo ./nids.py start
```

## What's Next?

1. **Review Documentation**
   - [README.md](README.md) - Complete documentation
   - [INSTALL.md](INSTALL.md) - Detailed installation guide

2. **Explore Examples**
   - `examples/api_examples.py` - Python API client examples
   - `examples/generate_test_traffic.sh` - Traffic generation

3. **Customize Configuration**
   - Adjust alert severity levels
   - Configure notifications
   - Set up log rotation

4. **Monitor Your Network**
   - Review alerts regularly
   - Analyze statistics
   - Export reports

## Support

- Check logs: `nids.log` and `/var/log/suricata/suricata.log`
- Run tests: `python test_nids.py`
- Review [INSTALL.md](INSTALL.md) for detailed troubleshooting

---

**You're all set!** Your NIDS is ready to protect your network.
