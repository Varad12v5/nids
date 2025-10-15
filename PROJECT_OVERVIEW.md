# Network Intrusion Detection System - Project Overview

## Project Summary

A comprehensive Python-based Network Intrusion Detection System (NIDS) that integrates with Suricata IDS to provide real-time network traffic monitoring, threat detection, and alert management.

## Key Features

### 🔍 Real-Time Monitoring
- Live network traffic analysis using Suricata IDS
- Real-time alert processing and notification
- File system monitoring of Suricata EVE JSON logs
- Colored console output for immediate visibility

### 📊 Alert Management
- SQLite database for persistent alert storage
- Advanced filtering by severity, IP address, and time range
- Alert categorization and classification
- Export functionality to JSON format

### 📈 Statistics & Analytics
- Comprehensive alert statistics
- Top source/destination IP tracking
- Alert signature frequency analysis
- Time-based trend analysis

### 🌐 Web Dashboard
- RESTful API for remote management
- System status monitoring
- Alert retrieval and filtering
- Suricata process control
- Traffic monitor management

### 🔔 Notifications
- Console notifications with color coding
- File-based alert logging
- Extensible notification system (email ready)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User Layer                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │   CLI    │  │   API    │  │  Python  │  │   Bash   │   │
│  │  nids.py │  │Dashboard │  │  Client  │  │  Scripts │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────┴──────────────────────────────────────┐
│                   Application Layer                          │
│  ┌────────────────────────────────────────────────────┐    │
│  │              NIDS Core (nids.py)                   │    │
│  │  - Configuration Management                        │    │
│  │  - Component Orchestration                         │    │
│  │  - Signal Handling                                 │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │  Suricata    │  │   Traffic    │  │    Alert     │    │
│  │   Manager    │  │   Monitor    │  │  Processor   │    │
│  │              │  │              │  │              │    │
│  │ - Start/Stop │  │ - EVE Watch  │  │ - Parse JSON │    │
│  │ - Status     │  │ - Process    │  │ - Store DB   │    │
│  │ - Rules      │  │ - Notify     │  │ - Statistics │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Dashboard (Flask API)                 │    │
│  │  - RESTful Endpoints                               │    │
│  │  - JSON Responses                                  │    │
│  │  - CORS Support                                    │    │
│  └────────────────────────────────────────────────────┘    │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────┴──────────────────────────────────────┐
│                     Data Layer                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │   SQLite     │  │  EVE JSON    │  │    Logs      │    │
│  │   Database   │  │    Logs      │  │   & Files    │    │
│  │              │  │              │  │              │    │
│  │ - Alerts     │  │ - Events     │  │ - nids.log   │    │
│  │ - Statistics │  │ - Flows      │  │ - alerts.log │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────┴──────────────────────────────────────┐
│                   Network Layer                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │                 Suricata IDS                       │    │
│  │  - Packet Capture                                  │    │
│  │  - Rule-based Detection                            │    │
│  │  - Protocol Analysis                               │    │
│  └────────────────────────────────────────────────────┘    │
│                          ▲                                   │
│                          │                                   │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Network Traffic                       │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
nids/
├── nids.py                      # Main application entry point
├── config.yaml                  # Configuration file
├── requirements.txt             # Python dependencies
├── setup.sh                     # Automated setup script
├── test_nids.py                # Test suite
│
├── src/                         # Source code modules
│   ├── __init__.py
│   ├── suricata_manager.py     # Suricata process management
│   ├── alert_processor.py      # Alert processing & storage
│   ├── traffic_monitor.py      # Real-time traffic monitoring
│   └── dashboard.py            # Web API dashboard
│
├── examples/                    # Example scripts
│   ├── api_examples.py         # Python API client examples
│   └── generate_test_traffic.sh # Traffic generation script
│
├── output/                      # Generated output (created at runtime)
│   ├── alerts.log              # Alert log file
│   └── *.json                  # Exported alert files
│
├── logs/                        # Application logs (created at runtime)
│
├── nids_alerts.db              # SQLite database (created at runtime)
│
└── Documentation
    ├── README.md               # Main documentation
    ├── QUICKSTART.md           # Quick start guide
    ├── INSTALL.md              # Detailed installation guide
    ├── PROJECT_OVERVIEW.md     # This file
    └── LICENSE                 # MIT License
```

## Core Components

### 1. Suricata Manager (`src/suricata_manager.py`)
**Purpose**: Manages the Suricata IDS process lifecycle

**Key Functions**:
- `start()` - Start Suricata IDS
- `stop()` - Stop Suricata IDS
- `restart()` - Restart Suricata IDS
- `is_running()` - Check if Suricata is running
- `get_status()` - Get detailed status information
- `update_rules()` - Update Suricata rules
- `check_suricata_installed()` - Verify Suricata installation

**Dependencies**: `subprocess`, `psutil`, `signal`

### 2. Alert Processor (`src/alert_processor.py`)
**Purpose**: Processes and stores alerts from Suricata EVE logs

**Key Functions**:
- `process_eve_entry()` - Parse EVE JSON entries
- `store_alert()` - Store alert in database
- `get_alerts()` - Retrieve alerts with filters
- `get_statistics()` - Generate alert statistics
- `export_alerts_to_json()` - Export alerts to file

**Database Schema**:
```sql
alerts (
    id, timestamp, alert_signature, alert_category,
    alert_severity, src_ip, src_port, dest_ip, dest_port,
    protocol, payload, raw_data, processed_at
)

statistics (
    id, date, total_alerts, high_severity, medium_severity,
    low_severity, unique_src_ips, unique_dest_ips, created_at
)
```

### 3. Traffic Monitor (`src/traffic_monitor.py`)
**Purpose**: Real-time monitoring of network traffic and alerts

**Key Functions**:
- `start()` - Start monitoring EVE log
- `stop()` - Stop monitoring
- `_process_entry()` - Process EVE log entries
- `_process_alert()` - Handle alert entries
- `_send_notification()` - Dispatch notifications
- `get_status()` - Get monitor status

**Features**:
- File system watching using `watchdog`
- Real-time alert processing
- Color-coded console output
- Multiple notification channels

### 4. Dashboard (`src/dashboard.py`)
**Purpose**: Web-based API for monitoring and management

**API Endpoints**:
```
GET  /                          - API information
GET  /api/status                - System status
GET  /api/alerts                - Get alerts (with filters)
GET  /api/statistics            - Alert statistics
POST /api/suricata/start        - Start Suricata
POST /api/suricata/stop         - Stop Suricata
POST /api/suricata/restart      - Restart Suricata
POST /api/monitor/start         - Start traffic monitor
POST /api/monitor/stop          - Stop traffic monitor
POST /api/export/alerts         - Export alerts
```

**Technology**: Flask with CORS support

### 5. Main Application (`nids.py`)
**Purpose**: Application orchestration and CLI interface

**Commands**:
- `start` - Start NIDS with all components
- `stop` - Stop all NIDS components
- `status` - Display system status
- `monitor` - Start only traffic monitor
- `dashboard` - Start only web dashboard

**Options**:
- `--config` - Specify config file
- `--dashboard` - Start with web dashboard
- `--no-suricata` - Don't start Suricata

## Data Flow

### Alert Processing Flow
```
Network Traffic
    ↓
Suricata IDS (Packet Analysis)
    ↓
EVE JSON Log (/var/log/suricata/eve.json)
    ↓
Traffic Monitor (File Watcher)
    ↓
Alert Processor (Parse & Validate)
    ↓
SQLite Database (Persistent Storage)
    ↓
Dashboard API (Query & Export)
    ↓
User Interface (CLI/API/Client)
```

### Notification Flow
```
Alert Detected
    ↓
Traffic Monitor
    ↓
├─→ Console (Colored Output)
├─→ File (alerts.log)
└─→ Email (Future Implementation)
```

## Configuration

### Main Configuration (`config.yaml`)

**Suricata Section**:
- Binary path and configuration
- Network interface selection
- Log file locations

**NIDS Section**:
- Alert severity levels
- Alert categories
- Output directories
- Notification settings

**Dashboard Section**:
- Host and port configuration
- Debug mode

**Database Section**:
- Database type and path

## Security Considerations

### Required Permissions
- **Root/sudo**: Required for packet capture
- **File Access**: Read/write to log directories
- **Network**: Access to network interfaces

### Best Practices
1. Run with minimal required privileges
2. Secure API endpoints with firewall rules
3. Implement authentication for production use
4. Regular rule updates
5. Log rotation and monitoring
6. Database backups

## Performance Characteristics

### Resource Usage
- **CPU**: 5-15% (depends on traffic volume)
- **Memory**: 100-500 MB (depends on alert volume)
- **Disk**: Grows with alerts (implement rotation)
- **Network**: Minimal overhead (passive monitoring)

### Scalability
- **Small Networks**: Single instance sufficient
- **Medium Networks**: Consider database optimization
- **Large Networks**: Multiple sensors with central database

### Optimization Tips
1. Adjust Suricata's `af-packet` settings
2. Implement alert aggregation
3. Use database indices effectively
4. Regular database maintenance
5. Log rotation policies

## Testing

### Unit Tests (`test_nids.py`)
- Configuration loading
- EVE JSON parsing
- Alert processing
- Database operations

### Integration Tests
- Suricata integration
- End-to-end alert flow
- API endpoint testing

### Test Traffic Generation
- `examples/generate_test_traffic.sh`
- Safe test patterns
- IDS signature testing

## Deployment Scenarios

### 1. Development/Testing
```bash
./nids.py start --dashboard
```

### 2. Production (Standalone)
```bash
sudo ./nids.py start
# Run as systemd service
```

### 3. Production (Distributed)
- Multiple sensors
- Central database
- Load balancer for API

### 4. Cloud Deployment
- Container-based (Docker)
- Kubernetes orchestration
- Cloud storage for logs

## Future Enhancements

### Planned Features
- [ ] Email notifications with templates
- [ ] Machine learning anomaly detection
- [ ] Threat intelligence integration
- [ ] Advanced web UI with charts
- [ ] Multi-sensor support
- [ ] PCAP file analysis
- [ ] Custom rule editor
- [ ] Alert correlation engine
- [ ] Automated response actions
- [ ] Integration with SIEM systems

### Extensibility Points
1. **Notification System**: Add new notification channels
2. **Database Backend**: Support PostgreSQL/MySQL
3. **Alert Processing**: Custom alert enrichment
4. **API Extensions**: Additional endpoints
5. **Visualization**: Dashboard UI components

## Dependencies

### Core Dependencies
- **Python 3.8+**: Application runtime
- **Suricata**: IDS engine
- **SQLite**: Database (included with Python)

### Python Packages
- `pyyaml`: Configuration parsing
- `flask`: Web framework
- `flask-cors`: CORS support
- `watchdog`: File system monitoring
- `psutil`: Process management
- `colorama`: Terminal colors
- `requests`: HTTP client (examples)
- `python-dateutil`: Date handling

## Contributing Guidelines

### Code Style
- Follow PEP 8
- Use type hints
- Document functions with docstrings
- Keep functions focused and small

### Testing
- Write tests for new features
- Ensure existing tests pass
- Test with different configurations

### Documentation
- Update README for new features
- Add examples for new functionality
- Keep API documentation current

## Support & Resources

### Documentation
- [README.md](README.md) - Complete guide
- [QUICKSTART.md](QUICKSTART.md) - Quick start
- [INSTALL.md](INSTALL.md) - Installation details

### External Resources
- [Suricata Documentation](https://suricata.readthedocs.io/)
- [Suricata Rules](https://rules.emergingthreats.net/)
- [OISF](https://oisf.net/)

### Troubleshooting
1. Check application logs: `nids.log`
2. Check Suricata logs: `/var/log/suricata/suricata.log`
3. Run tests: `python test_nids.py`
4. Verify configuration: `config.yaml`

## License

MIT License - See [LICENSE](LICENSE) file for details

## Acknowledgments

- **Suricata IDS**: Open-source IDS/IPS engine
- **OISF**: Open Information Security Foundation
- **Community**: Contributors and users

---

**Project Status**: Production Ready ✓

**Version**: 1.0.0

**Last Updated**: 2024

**Maintainer**: NIDS Team
