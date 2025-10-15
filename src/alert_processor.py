"""
Alert Processor Module
Processes and analyzes alerts from Suricata EVE JSON logs.
"""

import json
import logging
import sqlite3
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path


class AlertProcessor:
    """Processes and stores alerts from Suricata."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Alert Processor.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.nids_config = config.get('nids', {})
        self.db_config = config.get('database', {})
        self.db_path = self.db_config.get('path', './nids_alerts.db')
        self.output_dir = Path(self.nids_config.get('output_dir', './output'))
        self.logger = logging.getLogger(__name__)
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize database
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database for storing alerts."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create alerts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    alert_signature TEXT,
                    alert_category TEXT,
                    alert_severity INTEGER,
                    src_ip TEXT,
                    src_port INTEGER,
                    dest_ip TEXT,
                    dest_port INTEGER,
                    protocol TEXT,
                    payload TEXT,
                    raw_data TEXT,
                    processed_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create statistics table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS statistics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    total_alerts INTEGER,
                    high_severity INTEGER,
                    medium_severity INTEGER,
                    low_severity INTEGER,
                    unique_src_ips INTEGER,
                    unique_dest_ips INTEGER,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create indices for faster queries
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_timestamp 
                ON alerts(timestamp)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_severity 
                ON alerts(alert_severity)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_src_ip 
                ON alerts(src_ip)
            ''')
            
            conn.commit()
            conn.close()
            self.logger.info(f"Database initialized at {self.db_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize database: {e}")
    
    def process_eve_entry(self, entry: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Process a single EVE JSON entry.
        
        Args:
            entry: EVE JSON entry dictionary
            
        Returns:
            Processed alert dictionary or None if not an alert
        """
        try:
            # Only process alert events
            if entry.get('event_type') != 'alert':
                return None
            
            alert_data = entry.get('alert', {})
            
            # Extract alert information
            processed_alert = {
                'timestamp': entry.get('timestamp', ''),
                'alert_signature': alert_data.get('signature', 'Unknown'),
                'alert_category': alert_data.get('category', 'Unknown'),
                'alert_severity': alert_data.get('severity', 3),
                'src_ip': entry.get('src_ip', ''),
                'src_port': entry.get('src_port', 0),
                'dest_ip': entry.get('dest_ip', ''),
                'dest_port': entry.get('dest_port', 0),
                'protocol': entry.get('proto', ''),
                'payload': entry.get('payload', ''),
                'raw_data': json.dumps(entry)
            }
            
            return processed_alert
            
        except Exception as e:
            self.logger.error(f"Error processing EVE entry: {e}")
            return None
    
    def store_alert(self, alert: Dict[str, Any]) -> bool:
        """
        Store alert in database.
        
        Args:
            alert: Alert dictionary
            
        Returns:
            True if stored successfully, False otherwise
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO alerts (
                    timestamp, alert_signature, alert_category, alert_severity,
                    src_ip, src_port, dest_ip, dest_port, protocol, payload, raw_data
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                alert['timestamp'],
                alert['alert_signature'],
                alert['alert_category'],
                alert['alert_severity'],
                alert['src_ip'],
                alert['src_port'],
                alert['dest_ip'],
                alert['dest_port'],
                alert['protocol'],
                alert['payload'],
                alert['raw_data']
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to store alert: {e}")
            return False
    
    def get_alerts(
        self,
        limit: int = 100,
        severity: Optional[int] = None,
        src_ip: Optional[str] = None,
        dest_ip: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve alerts from database with optional filters.
        
        Args:
            limit: Maximum number of alerts to retrieve
            severity: Filter by severity level
            src_ip: Filter by source IP
            dest_ip: Filter by destination IP
            start_time: Filter by start timestamp
            end_time: Filter by end timestamp
            
        Returns:
            List of alert dictionaries
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            query = "SELECT * FROM alerts WHERE 1=1"
            params = []
            
            if severity is not None:
                query += " AND alert_severity = ?"
                params.append(severity)
            
            if src_ip:
                query += " AND src_ip = ?"
                params.append(src_ip)
            
            if dest_ip:
                query += " AND dest_ip = ?"
                params.append(dest_ip)
            
            if start_time:
                query += " AND timestamp >= ?"
                params.append(start_time)
            
            if end_time:
                query += " AND timestamp <= ?"
                params.append(end_time)
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            alerts = [dict(row) for row in rows]
            conn.close()
            
            return alerts
            
        except Exception as e:
            self.logger.error(f"Failed to retrieve alerts: {e}")
            return []
    
    def get_statistics(self, days: int = 7) -> Dict[str, Any]:
        """
        Get alert statistics for the specified number of days.
        
        Args:
            days: Number of days to include in statistics
            
        Returns:
            Dictionary containing statistics
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Total alerts
            cursor.execute(
                "SELECT COUNT(*) FROM alerts WHERE timestamp >= datetime('now', '-' || ? || ' days')",
                (days,)
            )
            total_alerts = cursor.fetchone()[0]
            
            # Alerts by severity
            cursor.execute('''
                SELECT alert_severity, COUNT(*) 
                FROM alerts 
                WHERE timestamp >= datetime('now', '-' || ? || ' days')
                GROUP BY alert_severity
            ''', (days,))
            severity_counts = dict(cursor.fetchall())
            
            # Top source IPs
            cursor.execute('''
                SELECT src_ip, COUNT(*) as count 
                FROM alerts 
                WHERE timestamp >= datetime('now', '-' || ? || ' days')
                GROUP BY src_ip 
                ORDER BY count DESC 
                LIMIT 10
            ''', (days,))
            top_src_ips = [{'ip': row[0], 'count': row[1]} for row in cursor.fetchall()]
            
            # Top destination IPs
            cursor.execute('''
                SELECT dest_ip, COUNT(*) as count 
                FROM alerts 
                WHERE timestamp >= datetime('now', '-' || ? || ' days')
                GROUP BY dest_ip 
                ORDER BY count DESC 
                LIMIT 10
            ''', (days,))
            top_dest_ips = [{'ip': row[0], 'count': row[1]} for row in cursor.fetchall()]
            
            # Top alert signatures
            cursor.execute('''
                SELECT alert_signature, COUNT(*) as count 
                FROM alerts 
                WHERE timestamp >= datetime('now', '-' || ? || ' days')
                GROUP BY alert_signature 
                ORDER BY count DESC 
                LIMIT 10
            ''', (days,))
            top_signatures = [{'signature': row[0], 'count': row[1]} for row in cursor.fetchall()]
            
            conn.close()
            
            return {
                'total_alerts': total_alerts,
                'high_severity': severity_counts.get(1, 0),
                'medium_severity': severity_counts.get(2, 0),
                'low_severity': severity_counts.get(3, 0),
                'top_src_ips': top_src_ips,
                'top_dest_ips': top_dest_ips,
                'top_signatures': top_signatures,
                'period_days': days
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get statistics: {e}")
            return {}
    
    def export_alerts_to_json(self, filename: str, limit: int = 1000) -> bool:
        """
        Export alerts to JSON file.
        
        Args:
            filename: Output filename
            limit: Maximum number of alerts to export
            
        Returns:
            True if exported successfully, False otherwise
        """
        try:
            alerts = self.get_alerts(limit=limit)
            output_path = self.output_dir / filename
            
            with open(output_path, 'w') as f:
                json.dump(alerts, f, indent=2)
            
            self.logger.info(f"Exported {len(alerts)} alerts to {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to export alerts: {e}")
            return False
