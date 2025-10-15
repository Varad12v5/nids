#!/usr/bin/env python3
"""
Test script for NIDS components
"""

import os
import sys
import yaml
import json
import tempfile
from pathlib import Path

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from alert_processor import AlertProcessor


def test_alert_processor():
    """Test alert processor functionality."""
    print("Testing Alert Processor...")
    
    # Create temporary config
    config = {
        'nids': {
            'output_dir': tempfile.mkdtemp()
        },
        'database': {
            'type': 'sqlite',
            'path': os.path.join(tempfile.mkdtemp(), 'test_alerts.db')
        }
    }
    
    # Initialize processor
    processor = AlertProcessor(config)
    
    # Test EVE entry processing
    test_entry = {
        'timestamp': '2024-01-01T12:00:00.000000+0000',
        'event_type': 'alert',
        'alert': {
            'signature': 'ET SCAN Potential SSH Scan',
            'category': 'Detection of a Network Scan',
            'severity': 2
        },
        'src_ip': '192.168.1.100',
        'src_port': 54321,
        'dest_ip': '10.0.0.1',
        'dest_port': 22,
        'proto': 'TCP',
        'payload': 'test_payload'
    }
    
    # Process entry
    alert = processor.process_eve_entry(test_entry)
    if alert:
        print("✓ EVE entry processed successfully")
        
        # Store alert
        if processor.store_alert(alert):
            print("✓ Alert stored successfully")
        else:
            print("✗ Failed to store alert")
    else:
        print("✗ Failed to process EVE entry")
    
    # Test alert retrieval
    alerts = processor.get_alerts(limit=10)
    if alerts:
        print(f"✓ Retrieved {len(alerts)} alerts")
    else:
        print("✗ No alerts retrieved")
    
    # Test statistics
    stats = processor.get_statistics(days=7)
    if stats:
        print(f"✓ Statistics generated: {stats.get('total_alerts', 0)} total alerts")
    else:
        print("✗ Failed to generate statistics")
    
    print("\nAlert Processor tests completed!\n")


def test_config_loading():
    """Test configuration loading."""
    print("Testing Configuration Loading...")
    
    config_path = 'config.yaml'
    if not os.path.exists(config_path):
        print(f"✗ Config file not found: {config_path}")
        return
    
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        # Check required sections
        required_sections = ['suricata', 'nids', 'dashboard', 'database']
        for section in required_sections:
            if section in config:
                print(f"✓ Config section '{section}' found")
            else:
                print(f"✗ Config section '{section}' missing")
        
        print("\nConfiguration tests completed!\n")
        
    except Exception as e:
        print(f"✗ Error loading config: {e}")


def test_eve_json_parsing():
    """Test EVE JSON parsing."""
    print("Testing EVE JSON Parsing...")
    
    # Sample EVE JSON entries
    test_entries = [
        {
            'timestamp': '2024-01-01T12:00:00.000000+0000',
            'event_type': 'alert',
            'alert': {
                'signature': 'Test Alert 1',
                'category': 'Test Category',
                'severity': 1
            },
            'src_ip': '192.168.1.1',
            'dest_ip': '10.0.0.1'
        },
        {
            'timestamp': '2024-01-01T12:01:00.000000+0000',
            'event_type': 'flow',
            'flow': {
                'pkts_toserver': 10,
                'pkts_toclient': 8
            }
        }
    ]
    
    for i, entry in enumerate(test_entries, 1):
        try:
            json_str = json.dumps(entry)
            parsed = json.loads(json_str)
            print(f"✓ Entry {i} parsed successfully: {parsed.get('event_type')}")
        except Exception as e:
            print(f"✗ Entry {i} parsing failed: {e}")
    
    print("\nEVE JSON parsing tests completed!\n")


def main():
    """Run all tests."""
    print("="*60)
    print("NIDS Component Tests")
    print("="*60)
    print()
    
    test_config_loading()
    test_eve_json_parsing()
    test_alert_processor()
    
    print("="*60)
    print("All tests completed!")
    print("="*60)


if __name__ == '__main__':
    main()
