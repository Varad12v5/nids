"""
Traffic Monitor Module
Monitors Suricata EVE JSON logs in real-time and processes alerts.
"""

import json
import time
import logging
from pathlib import Path
from typing import Dict, Any, Callable, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)


class EVELogHandler(FileSystemEventHandler):
    """Handles file system events for EVE JSON log file."""
    
    def __init__(self, log_file: Path, callback: Callable):
        """
        Initialize EVE log handler.
        
        Args:
            log_file: Path to EVE JSON log file
            callback: Callback function to process new entries
        """
        self.log_file = log_file
        self.callback = callback
        self.last_position = 0
        self.logger = logging.getLogger(__name__)
        
        # Initialize position to end of file if it exists
        if self.log_file.exists():
            with open(self.log_file, 'r') as f:
                f.seek(0, 2)  # Seek to end
                self.last_position = f.tell()
    
    def on_modified(self, event):
        """Handle file modification events."""
        if isinstance(event, FileModifiedEvent) and Path(event.src_path) == self.log_file:
            self._process_new_entries()
    
    def _process_new_entries(self):
        """Process new entries in the EVE JSON log."""
        try:
            if not self.log_file.exists():
                return
            
            with open(self.log_file, 'r') as f:
                # Seek to last known position
                f.seek(self.last_position)
                
                # Read new lines
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            entry = json.loads(line)
                            self.callback(entry)
                        except json.JSONDecodeError as e:
                            self.logger.error(f"Failed to parse JSON: {e}")
                
                # Update position
                self.last_position = f.tell()
                
        except Exception as e:
            self.logger.error(f"Error processing EVE log entries: {e}")


class TrafficMonitor:
    """Monitors network traffic and processes alerts in real-time."""
    
    def __init__(self, config: Dict[str, Any], alert_processor):
        """
        Initialize Traffic Monitor.
        
        Args:
            config: Configuration dictionary
            alert_processor: AlertProcessor instance
        """
        self.config = config
        self.alert_processor = alert_processor
        self.suricata_config = config.get('suricata', {})
        self.nids_config = config.get('nids', {})
        self.eve_log_path = Path(self.suricata_config.get('eve_log', '/var/log/suricata/eve.json'))
        self.notifications_config = self.nids_config.get('notifications', {})
        self.observer: Optional[Observer] = None
        self.running = False
        self.alert_count = 0
        self.logger = logging.getLogger(__name__)
    
    def start(self):
        """Start monitoring traffic."""
        if self.running:
            self.logger.warning("Traffic monitor is already running")
            return
        
        try:
            self.logger.info(f"Starting traffic monitor on {self.eve_log_path}")
            
            # Create observer for file system events
            self.observer = Observer()
            event_handler = EVELogHandler(self.eve_log_path, self._process_entry)
            
            # Watch the directory containing the EVE log
            watch_dir = self.eve_log_path.parent
            if not watch_dir.exists():
                self.logger.warning(f"Log directory does not exist: {watch_dir}")
                self.logger.info("Creating log directory...")
                watch_dir.mkdir(parents=True, exist_ok=True)
            
            self.observer.schedule(event_handler, str(watch_dir), recursive=False)
            self.observer.start()
            
            self.running = True
            self.logger.info("Traffic monitor started successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to start traffic monitor: {e}")
            self.running = False
    
    def stop(self):
        """Stop monitoring traffic."""
        if not self.running:
            self.logger.warning("Traffic monitor is not running")
            return
        
        try:
            if self.observer:
                self.observer.stop()
                self.observer.join(timeout=5)
            
            self.running = False
            self.logger.info("Traffic monitor stopped")
            
        except Exception as e:
            self.logger.error(f"Error stopping traffic monitor: {e}")
    
    def _process_entry(self, entry: Dict[str, Any]):
        """
        Process a single EVE JSON entry.
        
        Args:
            entry: EVE JSON entry dictionary
        """
        try:
            event_type = entry.get('event_type', '')
            
            # Process alerts
            if event_type == 'alert':
                self._process_alert(entry)
            
            # Log other event types for debugging
            elif event_type in ['flow', 'http', 'dns', 'tls', 'ssh']:
                self.logger.debug(f"Event: {event_type}")
                
        except Exception as e:
            self.logger.error(f"Error processing entry: {e}")
    
    def _process_alert(self, entry: Dict[str, Any]):
        """
        Process an alert entry.
        
        Args:
            entry: Alert entry dictionary
        """
        try:
            # Process and store alert
            alert = self.alert_processor.process_eve_entry(entry)
            if not alert:
                return
            
            # Store in database
            self.alert_processor.store_alert(alert)
            self.alert_count += 1
            
            # Send notifications
            if self.notifications_config.get('enabled', True):
                self._send_notification(alert)
            
        except Exception as e:
            self.logger.error(f"Error processing alert: {e}")
    
    def _send_notification(self, alert: Dict[str, Any]):
        """
        Send notification for an alert.
        
        Args:
            alert: Alert dictionary
        """
        try:
            # Console notification
            if self.notifications_config.get('console', True):
                self._print_alert(alert)
            
            # File notification
            if self.notifications_config.get('file', True):
                self._log_alert_to_file(alert)
            
            # Email notification (placeholder)
            if self.notifications_config.get('email', False):
                self._send_email_alert(alert)
                
        except Exception as e:
            self.logger.error(f"Error sending notification: {e}")
    
    def _print_alert(self, alert: Dict[str, Any]):
        """Print alert to console with color coding."""
        severity = alert.get('alert_severity', 3)
        
        # Color code by severity
        if severity == 1:
            color = Fore.RED
            severity_text = "HIGH"
        elif severity == 2:
            color = Fore.YELLOW
            severity_text = "MEDIUM"
        else:
            color = Fore.CYAN
            severity_text = "LOW"
        
        print(f"\n{color}{'='*80}")
        print(f"[ALERT] Severity: {severity_text}")
        print(f"Time: {alert.get('timestamp', 'N/A')}")
        print(f"Signature: {alert.get('alert_signature', 'Unknown')}")
        print(f"Category: {alert.get('alert_category', 'Unknown')}")
        print(f"Source: {alert.get('src_ip', 'N/A')}:{alert.get('src_port', 'N/A')}")
        print(f"Destination: {alert.get('dest_ip', 'N/A')}:{alert.get('dest_port', 'N/A')}")
        print(f"Protocol: {alert.get('protocol', 'N/A')}")
        print(f"{'='*80}{Style.RESET_ALL}\n")
    
    def _log_alert_to_file(self, alert: Dict[str, Any]):
        """Log alert to file."""
        try:
            output_dir = Path(self.nids_config.get('output_dir', './output'))
            output_dir.mkdir(parents=True, exist_ok=True)
            
            alert_file = output_dir / 'alerts.log'
            
            with open(alert_file, 'a') as f:
                f.write(f"{alert.get('timestamp', 'N/A')} | "
                       f"Severity: {alert.get('alert_severity', 'N/A')} | "
                       f"{alert.get('alert_signature', 'Unknown')} | "
                       f"{alert.get('src_ip', 'N/A')}:{alert.get('src_port', 'N/A')} -> "
                       f"{alert.get('dest_ip', 'N/A')}:{alert.get('dest_port', 'N/A')}\n")
                       
        except Exception as e:
            self.logger.error(f"Error logging alert to file: {e}")
    
    def _send_email_alert(self, alert: Dict[str, Any]):
        """Send email alert (placeholder for future implementation)."""
        # This would integrate with an email service
        self.logger.debug("Email notification not implemented yet")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current status of traffic monitor.
        
        Returns:
            Dictionary containing status information
        """
        return {
            'running': self.running,
            'alert_count': self.alert_count,
            'eve_log_path': str(self.eve_log_path),
            'eve_log_exists': self.eve_log_path.exists()
        }
