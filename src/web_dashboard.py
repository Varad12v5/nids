"""
Web Dashboard with Real-time Updates
Provides a modern UI for monitoring NIDS alerts and traffic.
"""

import json
import logging
from datetime import datetime, timedelta
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from typing import Dict, Any


class WebDashboard:
    """Enhanced web dashboard with real-time monitoring."""
    
    def __init__(self, config: Dict[str, Any], suricata_manager, alert_processor, traffic_monitor):
        """
        Initialize Web Dashboard.
        
        Args:
            config: Configuration dictionary
            suricata_manager: SuricataManager instance
            alert_processor: AlertProcessor instance
            traffic_monitor: TrafficMonitor instance
        """
        self.config = config
        self.dashboard_config = config.get('dashboard', {})
        self.suricata_manager = suricata_manager
        self.alert_processor = alert_processor
        self.traffic_monitor = traffic_monitor
        self.logger = logging.getLogger(__name__)
        
        # Initialize Flask app
        self.app = Flask(__name__, 
                        template_folder='../templates',
                        static_folder='../static')
        CORS(self.app)
        
        # Register routes
        self._register_routes()
    
    def _register_routes(self):
        """Register Flask routes."""
        
        @self.app.route('/')
        def index():
            """Dashboard home page."""
            return render_template('dashboard.html')
        
        @self.app.route('/api/status')
        def get_status():
            """Get system status."""
            try:
                suricata_status = self.suricata_manager.get_status()
                monitor_status = self.traffic_monitor.get_status()
                
                return jsonify({
                    'success': True,
                    'timestamp': datetime.now().isoformat(),
                    'suricata': suricata_status,
                    'monitor': monitor_status
                })
            except Exception as e:
                self.logger.error(f"Error getting status: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/alerts/recent')
        def get_recent_alerts():
            """Get recent alerts for real-time display."""
            try:
                limit = request.args.get('limit', 50, type=int)
                severity = request.args.get('severity', type=int)
                
                alerts = self.alert_processor.get_alerts(
                    limit=limit,
                    severity=severity
                )
                
                return jsonify({
                    'success': True,
                    'count': len(alerts),
                    'alerts': alerts
                })
            except Exception as e:
                self.logger.error(f"Error getting alerts: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/statistics/dashboard')
        def get_dashboard_stats():
            """Get comprehensive statistics for dashboard."""
            try:
                # Get statistics for different time periods
                stats_24h = self.alert_processor.get_statistics(days=1)
                stats_7d = self.alert_processor.get_statistics(days=7)
                
                # Get alert trend (last 24 hours by hour)
                trend = self._get_alert_trend()
                
                # Get protocol distribution
                protocols = self._get_protocol_distribution()
                
                return jsonify({
                    'success': True,
                    'stats_24h': stats_24h,
                    'stats_7d': stats_7d,
                    'trend': trend,
                    'protocols': protocols
                })
            except Exception as e:
                self.logger.error(f"Error getting dashboard stats: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/alerts/severity')
        def get_alerts_by_severity():
            """Get alert counts by severity."""
            try:
                import sqlite3
                conn = sqlite3.connect(self.alert_processor.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT alert_severity, COUNT(*) as count
                    FROM alerts
                    WHERE timestamp >= datetime('now', '-24 hours')
                    GROUP BY alert_severity
                ''')
                
                results = cursor.fetchall()
                conn.close()
                
                severity_map = {1: 'high', 2: 'medium', 3: 'low'}
                data = {severity_map.get(row[0], 'unknown'): row[1] for row in results}
                
                return jsonify({
                    'success': True,
                    'data': data
                })
            except Exception as e:
                self.logger.error(f"Error getting severity stats: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/traffic/summary')
        def get_traffic_summary():
            """Get traffic summary statistics."""
            try:
                import sqlite3
                conn = sqlite3.connect(self.alert_processor.db_path)
                cursor = conn.cursor()
                
                # Total unique IPs
                cursor.execute('''
                    SELECT COUNT(DISTINCT src_ip) as unique_src,
                           COUNT(DISTINCT dest_ip) as unique_dest,
                           COUNT(*) as total_events
                    FROM alerts
                    WHERE timestamp >= datetime('now', '-24 hours')
                ''')
                
                row = cursor.fetchone()
                
                # Top protocols
                cursor.execute('''
                    SELECT protocol, COUNT(*) as count
                    FROM alerts
                    WHERE timestamp >= datetime('now', '-24 hours')
                    GROUP BY protocol
                    ORDER BY count DESC
                    LIMIT 5
                ''')
                
                protocols = [{'protocol': row[0], 'count': row[1]} for row in cursor.fetchall()]
                
                conn.close()
                
                return jsonify({
                    'success': True,
                    'unique_src_ips': row[0] if row else 0,
                    'unique_dest_ips': row[1] if row else 0,
                    'total_events': row[2] if row else 0,
                    'top_protocols': protocols
                })
            except Exception as e:
                self.logger.error(f"Error getting traffic summary: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/suricata/control', methods=['POST'])
        def control_suricata():
            """Control Suricata (start/stop/restart)."""
            try:
                action = request.json.get('action')
                
                if action == 'start':
                    success = self.suricata_manager.start()
                    message = 'Suricata started' if success else 'Failed to start'
                elif action == 'stop':
                    success = self.suricata_manager.stop()
                    message = 'Suricata stopped' if success else 'Failed to stop'
                elif action == 'restart':
                    success = self.suricata_manager.restart()
                    message = 'Suricata restarted' if success else 'Failed to restart'
                else:
                    return jsonify({'success': False, 'error': 'Invalid action'}), 400
                
                return jsonify({
                    'success': success,
                    'message': message
                })
            except Exception as e:
                self.logger.error(f"Error controlling Suricata: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
    
    def _get_alert_trend(self):
        """Get alert trend for last 24 hours."""
        try:
            import sqlite3
            conn = sqlite3.connect(self.alert_processor.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT strftime('%Y-%m-%d %H:00:00', timestamp) as hour,
                       COUNT(*) as count
                FROM alerts
                WHERE timestamp >= datetime('now', '-24 hours')
                GROUP BY hour
                ORDER BY hour
            ''')
            
            results = cursor.fetchall()
            conn.close()
            
            return [{'time': row[0], 'count': row[1]} for row in results]
        except Exception as e:
            self.logger.error(f"Error getting alert trend: {e}")
            return []
    
    def _get_protocol_distribution(self):
        """Get protocol distribution."""
        try:
            import sqlite3
            conn = sqlite3.connect(self.alert_processor.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT protocol, COUNT(*) as count
                FROM alerts
                WHERE timestamp >= datetime('now', '-24 hours')
                GROUP BY protocol
                ORDER BY count DESC
            ''')
            
            results = cursor.fetchall()
            conn.close()
            
            return [{'protocol': row[0], 'count': row[1]} for row in results]
        except Exception as e:
            self.logger.error(f"Error getting protocol distribution: {e}")
            return []
    
    def run(self):
        """Run the dashboard web server."""
        try:
            host = self.dashboard_config.get('host', '0.0.0.0')
            port = self.dashboard_config.get('port', 5000)
            debug = self.dashboard_config.get('debug', False)
            
            self.logger.info(f"Starting web dashboard on {host}:{port}")
            self.app.run(host=host, port=port, debug=debug, threaded=True)
            
        except Exception as e:
            self.logger.error(f"Failed to start dashboard: {e}")
