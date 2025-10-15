# Installation Guide

This guide provides detailed instructions for installing and configuring the Network Intrusion Detection System.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Installing Suricata](#installing-suricata)
3. [Installing NIDS](#installing-nids)
4. [Configuration](#configuration)
5. [Verification](#verification)
6. [Troubleshooting](#troubleshooting)

## System Requirements

### Hardware
- **CPU**: 2+ cores recommended
- **RAM**: 2GB minimum, 4GB+ recommended
- **Disk**: 10GB+ free space for logs and alerts
- **Network**: Network interface card with promiscuous mode support

### Software
- **OS**: Linux (Ubuntu 20.04+, Debian 10+, CentOS 7+, or similar)
- **Python**: 3.8 or higher
- **Privileges**: Root/sudo access for network monitoring

## Installing Suricata

### Ubuntu/Debian

```bash
# Update package list
sudo apt-get update

# Install Suricata
sudo apt-get install -y suricata

# Install additional tools
sudo apt-get install -y suricata-update jq

# Verify installation
suricata --version
```

### CentOS/RHEL

```bash
# Install EPEL repository
sudo yum install -y epel-release

# Install Suricata
sudo yum install -y suricata

# Install additional tools
sudo yum install -y jq

# Verify installation
suricata --version
```

### Configure Suricata

1. **Edit Suricata configuration:**
```bash
sudo nano /etc/suricata/suricata.yaml
```

2. **Set your network interface** (find the `af-packet` section):
```yaml
af-packet:
  - interface: eth0  # Change to your interface
    cluster-id: 99
    cluster-type: cluster_flow
```

3. **Update Suricata rules:**
```bash
sudo suricata-update
sudo suricata-update list-sources
sudo suricata-update enable-source et/open
sudo suricata-update
```

4. **Test Suricata configuration:**
```bash
sudo suricata -T -c /etc/suricata/suricata.yaml -v
```

## Installing NIDS

### Method 1: Automated Setup (Recommended)

```bash
# Navigate to NIDS directory
cd /home/varad/nids

# Run setup script
chmod +x setup.sh
./setup.sh
```

### Method 2: Manual Setup

```bash
# Navigate to NIDS directory
cd /home/varad/nids

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p output logs

# Make main script executable
chmod +x nids.py
chmod +x test_nids.py
```

## Configuration

### 1. Identify Your Network Interface

```bash
# List all network interfaces
ip link show

# Or use ifconfig
ifconfig -a
```

Common interface names:
- `eth0`, `eth1` - Ethernet interfaces
- `wlan0`, `wlan1` - Wireless interfaces
- `ens33`, `ens34` - Newer naming convention
- `enp0s3`, `enp0s8` - PCI-based naming

### 2. Edit NIDS Configuration

```bash
nano config.yaml
```

**Key settings to configure:**

```yaml
suricata:
  interface: "eth0"  # Change to your interface
  binary_path: "/usr/bin/suricata"
  config_file: "/etc/suricata/suricata.yaml"
  eve_log: "/var/log/suricata/eve.json"

nids:
  output_dir: "./output"
  log_file: "./nids.log"
  notifications:
    enabled: true
    console: true
    file: true

dashboard:
  enabled: true
  host: "0.0.0.0"
  port: 5000
```

### 3. Set Permissions

```bash
# Ensure log directory exists and is writable
sudo mkdir -p /var/log/suricata
sudo chmod 755 /var/log/suricata

# If running as non-root, add user to necessary groups
sudo usermod -a -G suricata $USER
```

## Verification

### 1. Test Configuration

```bash
# Activate virtual environment
source venv/bin/activate

# Run tests
python test_nids.py
```

### 2. Test Suricata

```bash
# Start Suricata manually
sudo suricata -c /etc/suricata/suricata.yaml -i eth0 -v

# In another terminal, check if it's running
ps aux | grep suricata

# Check logs
sudo tail -f /var/log/suricata/suricata.log
```

### 3. Test NIDS

```bash
# Check status (should show Suricata not running if you stopped it)
sudo ./nids.py status

# Start NIDS
sudo ./nids.py start

# Check status again
sudo ./nids.py status

# Generate test traffic (in another terminal)
ping -c 10 google.com
curl http://testmyids.com

# Check for alerts
sudo ./nids.py status
```

## Troubleshooting

### Issue: Permission Denied

**Solution:**
```bash
# Run with sudo
sudo ./nids.py start

# Or set capabilities (advanced)
sudo setcap cap_net_raw,cap_net_admin=eip /usr/bin/suricata
```

### Issue: Suricata Not Found

**Solution:**
```bash
# Find Suricata binary
which suricata

# Update config.yaml with correct path
nano config.yaml
```

### Issue: No Alerts Appearing

**Possible causes and solutions:**

1. **Wrong interface:**
```bash
# List interfaces with traffic
sudo tcpdump -D
# Update config.yaml with correct interface
```

2. **No rules loaded:**
```bash
# Update rules
sudo suricata-update
sudo systemctl restart suricata
```

3. **Firewall blocking:**
```bash
# Check firewall status
sudo ufw status
sudo iptables -L
```

4. **Insufficient permissions:**
```bash
# Run with sudo
sudo ./nids.py start
```

### Issue: EVE Log Not Found

**Solution:**
```bash
# Create log directory
sudo mkdir -p /var/log/suricata

# Set permissions
sudo chmod 755 /var/log/suricata

# Restart Suricata
sudo ./nids.py stop
sudo ./nids.py start
```

### Issue: Database Errors

**Solution:**
```bash
# Remove old database
rm nids_alerts.db

# Restart NIDS
sudo ./nids.py start
```

### Issue: Port Already in Use (Dashboard)

**Solution:**
```bash
# Find process using port 5000
sudo lsof -i :5000

# Kill the process or change port in config.yaml
nano config.yaml
# Change dashboard.port to different value
```

## Post-Installation

### 1. Enable Automatic Startup (Optional)

Create a systemd service:

```bash
sudo nano /etc/systemd/system/nids.service
```

Add:
```ini
[Unit]
Description=Network Intrusion Detection System
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/home/varad/nids
ExecStart=/home/varad/nids/venv/bin/python /home/varad/nids/nids.py start
ExecStop=/home/varad/nids/venv/bin/python /home/varad/nids/nids.py stop
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable nids
sudo systemctl start nids
sudo systemctl status nids
```

### 2. Configure Log Rotation

Create logrotate config:
```bash
sudo nano /etc/logrotate.d/nids
```

Add:
```
/home/varad/nids/nids.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}

/var/log/suricata/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}
```

### 3. Set Up Monitoring

Add to crontab for periodic checks:
```bash
crontab -e
```

Add:
```
*/5 * * * * /home/varad/nids/venv/bin/python /home/varad/nids/nids.py status >> /home/varad/nids/logs/status.log 2>&1
```

## Next Steps

1. Review the [README.md](README.md) for usage instructions
2. Familiarize yourself with the API endpoints
3. Configure alert thresholds and notification preferences
4. Set up regular rule updates
5. Monitor system performance and adjust as needed

## Getting Help

If you encounter issues:
1. Check the logs: `nids.log` and `/var/log/suricata/suricata.log`
2. Run tests: `python test_nids.py`
3. Verify Suricata: `sudo suricata -T -c /etc/suricata/suricata.yaml`
4. Check system resources: `htop` or `top`

## Security Notes

- Always run NIDS with minimal required privileges
- Secure the dashboard with firewall rules
- Regularly update Suricata rules
- Monitor disk space usage
- Review alerts regularly
- Keep system and dependencies updated

---

**Installation complete!** You're now ready to use the Network Intrusion Detection System.
