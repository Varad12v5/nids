#!/usr/bin/env python3
"""
Network Intrusion Detection System (NIDS)
Main application entry point.
"""

import os
import sys
import yaml
import logging
import argparse
import signal
from pathlib import Path
from typing import Optional

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from suricata_manager import SuricataManager
from alert_processor import AlertProcessor
from traffic_monitor import TrafficMonitor
from web_dashboard import WebDashboard


class NIDS:
    """Main NIDS application class."""
    
    def __init__(self, config_path: str = 'config.yaml'):
        """
        Initialize NIDS.
        
        Args:
            config_path: Path to configuration file
        """
        self.config_path = config_path
        self.config = self._load_config()
        self.logger = self._setup_logging()
        
        # Initialize components
        self.suricata_manager = SuricataManager(self.config)
        self.alert_processor = AlertProcessor(self.config)
        self.traffic_monitor = TrafficMonitor(self.config, self.alert_processor)
        self.dashboard: Optional[Dashboard] = None
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _load_config(self) -> dict:
        """Load configuration from YAML file."""
        try:
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
            sys.exit(1)
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration."""
        log_file = self.config.get('nids', {}).get('log_file', 'nids.log')
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        
        return logging.getLogger(__name__)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        self.logger.info(f"Received signal {signum}, shutting down...")
        self.stop()
        sys.exit(0)
    
    def start(self, start_suricata: bool = True, start_monitor: bool = True, start_dashboard: bool = False):
        """
        Start NIDS components.
        
        Args:
            start_suricata: Whether to start Suricata
            start_monitor: Whether to start traffic monitor
            start_dashboard: Whether to start web dashboard
        """
        self.logger.info("Starting Network Intrusion Detection System")
        
        # Check if Suricata is installed
        if not self.suricata_manager.check_suricata_installed():
            self.logger.error("Suricata is not installed. Please install Suricata first.")
            self.logger.info("Installation instructions:")
            self.logger.info("  Ubuntu/Debian: sudo apt-get install suricata")
            self.logger.info("  CentOS/RHEL: sudo yum install suricata")
            return False
        
        # Start Suricata
        if start_suricata:
            self.logger.info("Starting Suricata IDS...")
            if not self.suricata_manager.start():
                self.logger.error("Failed to start Suricata")
                return False
        
        # Start traffic monitor
        if start_monitor:
            self.logger.info("Starting traffic monitor...")
            self.traffic_monitor.start()
        
        # Start dashboard
        if start_dashboard:
            self.logger.info("Starting web dashboard...")
            self.dashboard = WebDashboard(
                self.config,
                self.suricata_manager,
                self.alert_processor,
                self.traffic_monitor
            )
            self.dashboard.run()
        
        return True
    
    def stop(self):
        """Stop NIDS components."""
        self.logger.info("Stopping Network Intrusion Detection System")
        
        # Stop traffic monitor
        if self.traffic_monitor.running:
            self.logger.info("Stopping traffic monitor...")
            self.traffic_monitor.stop()
        
        # Stop Suricata
        if self.suricata_manager.is_running():
            self.logger.info("Stopping Suricata IDS...")
            self.suricata_manager.stop()
        
        self.logger.info("NIDS stopped successfully")
    
    def status(self):
        """Display NIDS status."""
        print("\n" + "="*80)
        print("Network Intrusion Detection System - Status")
        print("="*80)
        
        # Suricata status
        suricata_status = self.suricata_manager.get_status()
        print("\nSuricata IDS:")
        print(f"  Running: {suricata_status['running']}")
        if suricata_status['running']:
            print(f"  PID: {suricata_status['pid']}")
            print(f"  Interface: {suricata_status['interface']}")
            if 'cpu_percent' in suricata_status:
                print(f"  CPU: {suricata_status['cpu_percent']:.2f}%")
            if 'memory_mb' in suricata_status:
                print(f"  Memory: {suricata_status['memory_mb']:.2f} MB")
            if 'uptime_seconds' in suricata_status:
                uptime = int(suricata_status['uptime_seconds'])
                hours = uptime // 3600
                minutes = (uptime % 3600) // 60
                print(f"  Uptime: {hours}h {minutes}m")
        
        # Traffic monitor status
        monitor_status = self.traffic_monitor.get_status()
        print("\nTraffic Monitor:")
        print(f"  Running: {monitor_status['running']}")
        print(f"  Alerts Processed: {monitor_status['alert_count']}")
        print(f"  EVE Log: {monitor_status['eve_log_path']}")
        print(f"  EVE Log Exists: {monitor_status['eve_log_exists']}")
        
        # Alert statistics
        stats = self.alert_processor.get_statistics(days=1)
        print("\nAlert Statistics (Last 24 hours):")
        print(f"  Total Alerts: {stats.get('total_alerts', 0)}")
        print(f"  High Severity: {stats.get('high_severity', 0)}")
        print(f"  Medium Severity: {stats.get('medium_severity', 0)}")
        print(f"  Low Severity: {stats.get('low_severity', 0)}")
        
        print("\n" + "="*80 + "\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Network Intrusion Detection System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s start                    Start NIDS with Suricata and monitor
  %(prog)s start --dashboard        Start NIDS with web dashboard
  %(prog)s stop                     Stop NIDS
  %(prog)s status                   Show NIDS status
  %(prog)s monitor                  Start only traffic monitor
        """
    )
    
    parser.add_argument(
        'command',
        choices=['start', 'stop', 'status', 'monitor', 'dashboard'],
        help='Command to execute'
    )
    
    parser.add_argument(
        '--config',
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    
    parser.add_argument(
        '--dashboard',
        action='store_true',
        help='Start web dashboard'
    )
    
    parser.add_argument(
        '--no-suricata',
        action='store_true',
        help='Do not start Suricata (use existing instance)'
    )
    
    args = parser.parse_args()
    
    # Initialize NIDS
    nids = NIDS(config_path=args.config)
    
    # Execute command
    if args.command == 'start':
        nids.start(
            start_suricata=not args.no_suricata,
            start_monitor=True,
            start_dashboard=args.dashboard
        )
        
        if not args.dashboard:
            # Keep running
            try:
                print("\nNIDS is running. Press Ctrl+C to stop.")
                while True:
                    import time
                    time.sleep(1)
            except KeyboardInterrupt:
                nids.stop()
    
    elif args.command == 'stop':
        nids.stop()
    
    elif args.command == 'status':
        nids.status()
    
    elif args.command == 'monitor':
        nids.start(start_suricata=False, start_monitor=True, start_dashboard=False)
        try:
            print("\nTraffic monitor is running. Press Ctrl+C to stop.")
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            nids.stop()
    
    elif args.command == 'dashboard':
        nids.start(start_suricata=False, start_monitor=False, start_dashboard=True)


if __name__ == '__main__':
    main()
