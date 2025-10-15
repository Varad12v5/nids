"""
Dashboard Module
Web-based dashboard for monitoring and managing the NIDS.
"""

import json
import logging
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from typing import Dict, Any


class Dashboard:
    """Web dashboard for NIDS monitoring and management."""
    
    def __init__(self, config: Dict[str, Any], suricata_manager, alert_processor, traffic_monitor):
        """
        Initialize Dashboard.
        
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
        self.app = Flask(__name__)
        CORS(self.app)
        
        # Register routes
        self._register_routes()
    
    def _register_routes(self):
        """Register Flask routes."""
        
        @self.app.route('/')
        def index():
            """Dashboard home page."""
            return jsonify({
                'message': 'Network Intrusion Detection System API',
                'version': '1.0.0',
                'endpoints': {
                    '/api/status': 'Get system status',
                    '/api/alerts': 'Get recent alerts',
                    '/api/statistics': 'Get alert statistics',
                    '/api/suricata/start': 'Start Suricata',
                    '/api/suricata/stop': 'Stop Suricata',
                    '/api/suricata/restart': 'Restart Suricata',
                    '/api/monitor/start': 'Start traffic monitor',
                    '/api/monitor/stop': 'Stop traffic monitor'
                }
            })
        
        @self.app.route('/api/status')
        def get_status():
            """Get overall system status."""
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
        
        @self.app.route('/api/alerts')
        def get_alerts():
            """Get recent alerts with optional filters."""
            try:
                limit = request.args.get('limit', 100, type=int)
                severity = request.args.get('severity', type=int)
                src_ip = request.args.get('src_ip')
                dest_ip = request.args.get('dest_ip')
                
                alerts = self.alert_processor.get_alerts(
                    limit=limit,
                    severity=severity,
                    src_ip=src_ip,
                    dest_ip=dest_ip
                )
                
                return jsonify({
                    'success': True,
                    'count': len(alerts),
                    'alerts': alerts
                })
            except Exception as e:
                self.logger.error(f"Error getting alerts: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/statistics')
        def get_statistics():
            """Get alert statistics."""
            try:
                days = request.args.get('days', 7, type=int)
                stats = self.alert_processor.get_statistics(days=days)
                
                return jsonify({
                    'success': True,
                    'statistics': stats
                })
            except Exception as e:
                self.logger.error(f"Error getting statistics: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/suricata/start', methods=['POST'])
        def start_suricata():
            """Start Suricata IDS."""
            try:
                success = self.suricata_manager.start()
                return jsonify({
                    'success': success,
                    'message': 'Suricata started' if success else 'Failed to start Suricata'
                })
            except Exception as e:
                self.logger.error(f"Error starting Suricata: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/suricata/stop', methods=['POST'])
        def stop_suricata():
            """Stop Suricata IDS."""
            try:
                success = self.suricata_manager.stop()
                return jsonify({
                    'success': success,
                    'message': 'Suricata stopped' if success else 'Failed to stop Suricata'
                })
            except Exception as e:
                self.logger.error(f"Error stopping Suricata: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/suricata/restart', methods=['POST'])
        def restart_suricata():
            """Restart Suricata IDS."""
            try:
                success = self.suricata_manager.restart()
                return jsonify({
                    'success': success,
                    'message': 'Suricata restarted' if success else 'Failed to restart Suricata'
                })
            except Exception as e:
                self.logger.error(f"Error restarting Suricata: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/monitor/start', methods=['POST'])
        def start_monitor():
            """Start traffic monitor."""
            try:
                self.traffic_monitor.start()
                return jsonify({
                    'success': True,
                    'message': 'Traffic monitor started'
                })
            except Exception as e:
                self.logger.error(f"Error starting monitor: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/monitor/stop', methods=['POST'])
        def stop_monitor():
            """Stop traffic monitor."""
            try:
                self.traffic_monitor.stop()
                return jsonify({
                    'success': True,
                    'message': 'Traffic monitor stopped'
                })
            except Exception as e:
                self.logger.error(f"Error stopping monitor: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
        
        @self.app.route('/api/export/alerts', methods=['POST'])
        def export_alerts():
            """Export alerts to JSON file."""
            try:
                limit = request.json.get('limit', 1000) if request.json else 1000
                filename = f"alerts_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                
                success = self.alert_processor.export_alerts_to_json(filename, limit)
                
                return jsonify({
                    'success': success,
                    'filename': filename if success else None,
                    'message': f'Exported to {filename}' if success else 'Export failed'
                })
            except Exception as e:
                self.logger.error(f"Error exporting alerts: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
    
    def run(self):
        """Run the dashboard web server."""
        try:
            host = self.dashboard_config.get('host', '0.0.0.0')
            port = self.dashboard_config.get('port', 5000)
            debug = self.dashboard_config.get('debug', False)
            
            self.logger.info(f"Starting dashboard on {host}:{port}")
            self.app.run(host=host, port=port, debug=debug)
            
        except Exception as e:
            self.logger.error(f"Failed to start dashboard: {e}")
