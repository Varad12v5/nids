#!/usr/bin/env python3
"""
API Examples for NIDS Dashboard
Demonstrates how to interact with the NIDS API programmatically.
"""

import requests
import json
from datetime import datetime


class NIDSClient:
    """Client for interacting with NIDS API."""
    
    def __init__(self, base_url='http://localhost:5000'):
        """
        Initialize NIDS client.
        
        Args:
            base_url: Base URL of NIDS API
        """
        self.base_url = base_url
    
    def get_status(self):
        """Get system status."""
        response = requests.get(f'{self.base_url}/api/status')
        return response.json()
    
    def get_alerts(self, limit=100, severity=None, src_ip=None, dest_ip=None):
        """
        Get alerts with optional filters.
        
        Args:
            limit: Maximum number of alerts to retrieve
            severity: Filter by severity (1=High, 2=Medium, 3=Low)
            src_ip: Filter by source IP
            dest_ip: Filter by destination IP
        """
        params = {'limit': limit}
        if severity:
            params['severity'] = severity
        if src_ip:
            params['src_ip'] = src_ip
        if dest_ip:
            params['dest_ip'] = dest_ip
        
        response = requests.get(f'{self.base_url}/api/alerts', params=params)
        return response.json()
    
    def get_statistics(self, days=7):
        """
        Get alert statistics.
        
        Args:
            days: Number of days to include in statistics
        """
        response = requests.get(f'{self.base_url}/api/statistics', params={'days': days})
        return response.json()
    
    def start_suricata(self):
        """Start Suricata IDS."""
        response = requests.post(f'{self.base_url}/api/suricata/start')
        return response.json()
    
    def stop_suricata(self):
        """Stop Suricata IDS."""
        response = requests.post(f'{self.base_url}/api/suricata/stop')
        return response.json()
    
    def restart_suricata(self):
        """Restart Suricata IDS."""
        response = requests.post(f'{self.base_url}/api/suricata/restart')
        return response.json()
    
    def start_monitor(self):
        """Start traffic monitor."""
        response = requests.post(f'{self.base_url}/api/monitor/start')
        return response.json()
    
    def stop_monitor(self):
        """Stop traffic monitor."""
        response = requests.post(f'{self.base_url}/api/monitor/stop')
        return response.json()
    
    def export_alerts(self, limit=1000):
        """
        Export alerts to JSON file.
        
        Args:
            limit: Maximum number of alerts to export
        """
        response = requests.post(
            f'{self.base_url}/api/export/alerts',
            json={'limit': limit}
        )
        return response.json()


def example_get_status():
    """Example: Get system status."""
    print("\n=== Example: Get System Status ===")
    client = NIDSClient()
    
    try:
        status = client.get_status()
        print(json.dumps(status, indent=2))
    except Exception as e:
        print(f"Error: {e}")


def example_get_alerts():
    """Example: Get recent alerts."""
    print("\n=== Example: Get Recent Alerts ===")
    client = NIDSClient()
    
    try:
        # Get last 10 alerts
        result = client.get_alerts(limit=10)
        print(f"Found {result['count']} alerts")
        
        for alert in result['alerts'][:5]:  # Show first 5
            print(f"\n- {alert['timestamp']}")
            print(f"  Signature: {alert['alert_signature']}")
            print(f"  Severity: {alert['alert_severity']}")
            print(f"  {alert['src_ip']}:{alert['src_port']} -> {alert['dest_ip']}:{alert['dest_port']}")
    except Exception as e:
        print(f"Error: {e}")


def example_get_high_severity_alerts():
    """Example: Get high severity alerts."""
    print("\n=== Example: Get High Severity Alerts ===")
    client = NIDSClient()
    
    try:
        result = client.get_alerts(limit=50, severity=1)
        print(f"Found {result['count']} high severity alerts")
        
        for alert in result['alerts'][:3]:
            print(f"\n- {alert['alert_signature']}")
            print(f"  Time: {alert['timestamp']}")
            print(f"  Source: {alert['src_ip']}")
    except Exception as e:
        print(f"Error: {e}")


def example_get_statistics():
    """Example: Get alert statistics."""
    print("\n=== Example: Get Alert Statistics ===")
    client = NIDSClient()
    
    try:
        result = client.get_statistics(days=7)
        stats = result['statistics']
        
        print(f"\nStatistics for last {stats['period_days']} days:")
        print(f"Total Alerts: {stats['total_alerts']}")
        print(f"High Severity: {stats['high_severity']}")
        print(f"Medium Severity: {stats['medium_severity']}")
        print(f"Low Severity: {stats['low_severity']}")
        
        print("\nTop Source IPs:")
        for item in stats['top_src_ips'][:5]:
            print(f"  {item['ip']}: {item['count']} alerts")
        
        print("\nTop Alert Signatures:")
        for item in stats['top_signatures'][:5]:
            print(f"  {item['signature']}: {item['count']} occurrences")
    except Exception as e:
        print(f"Error: {e}")


def example_filter_by_ip():
    """Example: Filter alerts by IP address."""
    print("\n=== Example: Filter Alerts by IP ===")
    client = NIDSClient()
    
    try:
        # Replace with an actual IP from your network
        target_ip = "192.168.1.100"
        
        result = client.get_alerts(limit=20, src_ip=target_ip)
        print(f"Found {result['count']} alerts from {target_ip}")
        
        for alert in result['alerts'][:3]:
            print(f"\n- {alert['alert_signature']}")
            print(f"  Destination: {alert['dest_ip']}:{alert['dest_port']}")
    except Exception as e:
        print(f"Error: {e}")


def example_export_alerts():
    """Example: Export alerts to file."""
    print("\n=== Example: Export Alerts ===")
    client = NIDSClient()
    
    try:
        result = client.export_alerts(limit=500)
        if result['success']:
            print(f"Alerts exported to: {result['filename']}")
        else:
            print("Export failed")
    except Exception as e:
        print(f"Error: {e}")


def example_control_suricata():
    """Example: Control Suricata (commented out for safety)."""
    print("\n=== Example: Control Suricata ===")
    print("Note: These commands are commented out for safety")
    print("Uncomment to use in production")
    
    # client = NIDSClient()
    
    # # Start Suricata
    # result = client.start_suricata()
    # print(f"Start Suricata: {result}")
    
    # # Check status
    # status = client.get_status()
    # print(f"Suricata running: {status['suricata']['running']}")
    
    # # Stop Suricata
    # result = client.stop_suricata()
    # print(f"Stop Suricata: {result}")


def main():
    """Run all examples."""
    print("="*60)
    print("NIDS API Examples")
    print("="*60)
    print("\nMake sure the NIDS dashboard is running:")
    print("  sudo ./nids.py start --dashboard")
    print("\nOr start just the dashboard:")
    print("  ./nids.py dashboard")
    
    try:
        # Test connection
        client = NIDSClient()
        response = requests.get(f'{client.base_url}/')
        print(f"\n✓ Connected to NIDS API at {client.base_url}")
        
        # Run examples
        example_get_status()
        example_get_alerts()
        example_get_high_severity_alerts()
        example_get_statistics()
        example_filter_by_ip()
        example_export_alerts()
        example_control_suricata()
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Could not connect to NIDS API")
        print("Make sure the dashboard is running on http://localhost:5000")
    except Exception as e:
        print(f"\n✗ Error: {e}")
    
    print("\n" + "="*60)
    print("Examples completed!")
    print("="*60)


if __name__ == '__main__':
    main()
