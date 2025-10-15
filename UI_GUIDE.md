# NIDS Web Dashboard Guide

## 🎨 Real-Time Web Dashboard

Your NIDS now includes a beautiful, real-time web dashboard for monitoring network security!

## Features

### 📊 Live Statistics
- **Real-time alert counts** by severity (High, Medium, Low)
- **24-hour alert totals**
- **Auto-refresh every 5 seconds**

### 🚨 Recent Alerts Display
- Live feed of the latest security alerts
- Color-coded by severity:
  - 🔴 **Red** - High severity threats
  - 🟡 **Yellow** - Medium severity warnings
  - 🔵 **Blue** - Low severity notifications
- Shows source/destination IPs and ports
- Protocol information
- Timestamps

### 🌐 Traffic Summary
- Unique source IP addresses
- Unique destination IP addresses
- Total events detected
- Top protocols in use

### 📈 Protocol Distribution
- Visual bar charts showing protocol usage
- Top 5 protocols by event count
- Percentage-based visualization

## 🚀 Starting the Dashboard

### Method 1: Start with NIDS
```bash
./start_nids.sh start --dashboard
```

### Method 2: Dashboard Only (without starting Suricata)
```bash
source venv/bin/activate
sudo venv/bin/python nids.py dashboard
```

## 🌐 Accessing the Dashboard

Once started, open your web browser and navigate to:

```
http://localhost:5000
```

Or from another machine on your network:
```
http://YOUR_SERVER_IP:5000
```

## 📱 Dashboard Layout

```
┌─────────────────────────────────────────────────────────┐
│  🛡️ Network Intrusion Detection System                  │
│  Real-time Security Monitoring Dashboard                │
│                                    [System Status Badge] │
├─────────────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │   HIGH   │ │  MEDIUM  │ │   LOW    │ │  TOTAL   │  │
│  │    0     │ │    2     │ │    0     │ │    2     │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘  │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────────────────┐ ┌─────────────────────┐  │
│  │  🚨 Recent Alerts       │ │ 📊 Traffic Summary  │  │
│  │                         │ │                     │  │
│  │  [Alert 1]              │ │  Unique Src IPs: 5  │  │
│  │  [Alert 2]              │ │  Unique Dst IPs: 8  │  │
│  │  [Alert 3]              │ │  Total Events: 150  │  │
│  │  ...                    │ │                     │  │
│  │                         │ │  Top Protocols:     │  │
│  │                         │ │  - TCP: 120         │  │
│  │                         │ │  - UDP: 25          │  │
│  └─────────────────────────┘ └─────────────────────┘  │
├─────────────────────────────────────────────────────────┤
│  🌐 Protocol Distribution (24h)                         │
│  ┌─────────────────────────────────────────────────┐  │
│  │  TCP     ████████████████████████░░░░░  120     │  │
│  │  UDP     ████████░░░░░░░░░░░░░░░░░░░░   25     │  │
│  │  ICMP    ███░░░░░░░░░░░░░░░░░░░░░░░░░    5     │  │
│  └─────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## 🎯 Dashboard Features

### Auto-Refresh
The dashboard automatically refreshes every 5 seconds to show:
- New alerts as they occur
- Updated statistics
- Current system status

### Color Coding
- **High Severity**: Red background, urgent attention needed
- **Medium Severity**: Yellow/orange background, should investigate
- **Low Severity**: Blue background, informational

### Responsive Design
- Works on desktop, tablet, and mobile devices
- Adapts to different screen sizes
- Modern, clean interface

## 🔧 Configuration

Edit `config.yaml` to customize dashboard settings:

```yaml
dashboard:
  enabled: true
  host: "0.0.0.0"    # Listen on all interfaces
  port: 5000          # Dashboard port
  debug: false        # Set to true for development
```

## 🛡️ Security Recommendations

### For Production Use:

1. **Use a reverse proxy** (nginx/Apache) with HTTPS
2. **Add authentication** (basic auth or OAuth)
3. **Restrict access** by IP address
4. **Use firewall rules** to limit dashboard access

Example nginx configuration:
```nginx
server {
    listen 443 ssl;
    server_name nids.yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 📊 API Endpoints

The dashboard uses these REST API endpoints:

- `GET /` - Dashboard HTML page
- `GET /api/status` - System status
- `GET /api/alerts/recent` - Recent alerts
- `GET /api/statistics/dashboard` - Dashboard statistics
- `GET /api/alerts/severity` - Alerts by severity
- `GET /api/traffic/summary` - Traffic summary
- `POST /api/suricata/control` - Control Suricata (start/stop/restart)

## 🧪 Testing the Dashboard

1. **Start the dashboard:**
   ```bash
   ./start_nids.sh start --dashboard
   ```

2. **Open browser to:**
   ```
   http://localhost:5000
   ```

3. **Generate test traffic** (in another terminal):
   ```bash
   curl http://testmyids.com
   cd examples && ./generate_test_traffic.sh
   ```

4. **Watch alerts appear** in real-time on the dashboard!

## 🎨 Customization

### Changing Colors
Edit `/home/varad/nids/templates/dashboard.html` and modify the CSS:

```css
/* High severity color */
.stat-card.high {
    border-left: 4px solid #ef4444;  /* Change this color */
}

/* Background gradient */
body {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
```

### Changing Refresh Rate
In `dashboard.html`, modify:
```javascript
const REFRESH_INTERVAL = 5000; // Change to desired milliseconds
```

## 🐛 Troubleshooting

### Dashboard won't start
```bash
# Check if port 5000 is already in use
sudo lsof -i :5000

# Try a different port in config.yaml
dashboard:
  port: 8080
```

### No alerts showing
```bash
# Verify NIDS is running
./start_nids.sh status

# Check if alerts exist in database
sqlite3 nids_alerts.db "SELECT COUNT(*) FROM alerts;"

# Generate test traffic
curl http://testmyids.com
```

### Dashboard shows "Error loading"
```bash
# Check NIDS logs
tail -f nids.log

# Verify database exists
ls -lh nids_alerts.db

# Check browser console for errors (F12)
```

## 📱 Mobile Access

Access the dashboard from your phone:

1. Find your server's IP address:
   ```bash
   ip addr show
   ```

2. Open browser on phone and navigate to:
   ```
   http://YOUR_SERVER_IP:5000
   ```

3. Add to home screen for quick access!

## 🎉 Features Coming Soon

- [ ] Alert filtering and search
- [ ] Historical charts and trends
- [ ] Export alerts to CSV/PDF
- [ ] Email notifications from UI
- [ ] User authentication
- [ ] Dark mode toggle
- [ ] Custom alert rules editor

## 💡 Tips

1. **Keep dashboard open** on a dedicated monitor for 24/7 monitoring
2. **Bookmark the URL** for quick access
3. **Use browser notifications** (future feature)
4. **Check regularly** even with auto-refresh
5. **Investigate high-severity alerts** immediately

---

**Enjoy your real-time NIDS dashboard!** 🛡️✨
