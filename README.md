# Network Intrusion Detection System (NIDS)

A Python-based Network Intrusion Detection System that leverages Suricata for real-time traffic analysis and threat detection.

## Features

- **Real-time Traffic Monitoring**: Monitors network traffic using Suricata IDS
- **Alert Processing**: Processes and stores alerts in SQLite database
- **Web Dashboard**: RESTful API for monitoring and management
- **Alert Notifications**: Console, file, and email notifications (email TBD)
- **Statistics & Reporting**: Comprehensive statistics and alert analysis
- **Export Functionality**: Export alerts to JSON format

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Network Traffic                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   Suricata IDS                               │
│  - Packet Capture & Analysis                                 │
│  - Rule-based Detection                                      │
│  - EVE JSON Logging                                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                Traffic Monitor                               │
│  - Real-time EVE Log Monitoring                             │
│  - Alert Processing                                          │
│  - Notification Dispatch                                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                Alert Processor                               │
│  - Alert Storage (SQLite)                                    │
│  - Statistics Generation                                     │
│  - Data Export                                               │
└─────────────────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Web Dashboard (Flask API)                       │
│  - System Status                                             │
│  - Alert Retrieval                                           │
│  - Statistics & Reports                                      │
└─────────────────────────────────────────────────────────────┘
```

## Prerequisites

### System Requirements
- Linux-based operating system (Ubuntu, Debian, CentOS, etc.)
- Python 3.8 or higher
- Root/sudo privileges (for network monitoring)

### Install Suricata

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install suricata
```

**CentOS/RHEL:**
```bash
sudo yum install epel-release
sudo yum install suricata
```

**Verify Installation:**
```bash
suricata --version
```

### Update Suricata Rules
```bash
sudo suricata-update
```

## Installation

1. **Clone or navigate to the project directory:**
```bash
cd /home/varad/nids
```

2. **Create a virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate
```

3. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure the system:**
Edit `config.yaml` to match your environment:
- Set the correct network interface (default: `eth0`)
- Adjust Suricata paths if needed
- Configure alert notification preferences

5. **Make the main script executable:**
```bash
chmod +x nids.py
```

## Configuration

The `config.yaml` file contains all configuration options:

### Key Configuration Sections

**Suricata Settings:**
```yaml
suricata:
  binary_path: "/usr/bin/suricata"
  interface: "eth0"  # Change to your network interface
  config_file: "/etc/suricata/suricata.yaml"
  eve_log: "/var/log/suricata/eve.json"
```

**NIDS Settings:**
```yaml
nids:
  output_dir: "./output"
  log_file: "./nids.log"
  realtime_monitoring: true
  notifications:
    enabled: true
    console: true
    file: true
```

**Dashboard Settings:**
```yaml
dashboard:
  enabled: true
  host: "0.0.0.0"
  port: 5000
```

## Usage

### Start NIDS

**Start with Suricata and Traffic Monitor:**
```bash
sudo ./nids.py start
```

**Start with Web Dashboard:**
```bash
sudo ./nids.py start --dashboard
```

**Start without starting Suricata (use existing instance):**
```bash
sudo ./nids.py start --no-suricata
```

### Stop NIDS

```bash
sudo ./nids.py stop
```

### Check Status

```bash
sudo ./nids.py status
```

### Monitor Only (without Suricata management)

```bash
sudo ./nids.py monitor
```

### Web Dashboard Only

```bash
./nids.py dashboard
```

## API Endpoints

When the dashboard is running, the following API endpoints are available:

### System Status
```bash
GET http://localhost:5000/api/status
```

### Get Alerts
```bash
# Get recent alerts
GET http://localhost:5000/api/alerts?limit=100

# Filter by severity (1=High, 2=Medium, 3=Low)
GET http://localhost:5000/api/alerts?severity=1

# Filter by IP
GET http://localhost:5000/api/alerts?src_ip=192.168.1.100
```

### Get Statistics
```bash
# Get statistics for last 7 days
GET http://localhost:5000/api/statistics

# Get statistics for specific period
GET http://localhost:5000/api/statistics?days=30
```

### Control Suricata
```bash
# Start Suricata
POST http://localhost:5000/api/suricata/start

# Stop Suricata
POST http://localhost:5000/api/suricata/stop

# Restart Suricata
POST http://localhost:5000/api/suricata/restart
```

### Control Traffic Monitor
```bash
# Start monitor
POST http://localhost:5000/api/monitor/start

# Stop monitor
POST http://localhost:5000/api/monitor/stop
```

### Export Alerts
```bash
POST http://localhost:5000/api/export/alerts
Content-Type: application/json

{
  "limit": 1000
}
```

## Project Structure

```
nids/
├── config.yaml              # Main configuration file
├── requirements.txt         # Python dependencies
├── nids.py                 # Main application entry point
├── README.md               # This file
├── src/
│   ├── __init__.py
│   ├── suricata_manager.py # Suricata process management
│   ├── alert_processor.py  # Alert processing and storage
│   ├── traffic_monitor.py  # Real-time traffic monitoring
│   └── dashboard.py        # Web dashboard and API
├── output/                 # Alert logs and exports
└── nids_alerts.db         # SQLite database (created on first run)
```

## Alert Severity Levels

- **1 (High)**: Critical threats requiring immediate attention
- **2 (Medium)**: Moderate threats that should be investigated
- **3 (Low)**: Low-priority alerts for informational purposes

## Troubleshooting

### Permission Denied
NIDS requires root privileges to capture network traffic:
```bash
sudo ./nids.py start
```

### Suricata Not Found
Ensure Suricata is installed and the path in `config.yaml` is correct:
```bash
which suricata
```

### No Alerts Appearing
1. Check if Suricata is running: `sudo ./nids.py status`
2. Verify the network interface is correct in `config.yaml`
3. Check Suricata logs: `sudo tail -f /var/log/suricata/suricata.log`
4. Ensure rules are updated: `sudo suricata-update`

### EVE Log Not Found
Create the log directory:
```bash
sudo mkdir -p /var/log/suricata
sudo chmod 755 /var/log/suricata
```

## Security Considerations

1. **Run with Minimal Privileges**: Only run as root when necessary for packet capture
2. **Secure the Dashboard**: Use firewall rules to restrict access to the dashboard port
3. **Database Security**: Protect the SQLite database file with appropriate permissions
4. **Log Rotation**: Implement log rotation to prevent disk space issues

## Performance Tuning

For high-traffic networks:
1. Adjust Suricata's `af-packet` settings in `/etc/suricata/suricata.yaml`
2. Increase database write buffer sizes
3. Consider using a more robust database (PostgreSQL, MySQL)
4. Implement alert aggregation to reduce duplicate processing

## Future Enhancements

- [ ] Email notifications
- [ ] Machine learning-based anomaly detection
- [ ] Integration with threat intelligence feeds
- [ ] Advanced visualization dashboard
- [ ] Multi-sensor support
- [ ] PCAP file analysis
- [ ] Custom rule management interface

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is provided as-is for educational and security monitoring purposes.

## Acknowledgments

- [Suricata IDS](https://suricata.io/) - Open-source IDS/IPS engine
- [OISF](https://oisf.net/) - Open Information Security Foundation

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review Suricata documentation: https://suricata.readthedocs.io/
3. Check system logs: `nids.log` and `/var/log/suricata/suricata.log`

---

**Note**: This NIDS is designed for network security monitoring and should be deployed in accordance with your organization's security policies and legal requirements.
