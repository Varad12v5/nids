"""
Suricata Manager Module
Handles Suricata process management, configuration, and monitoring.
"""

import os
import subprocess
import time
import signal
import logging
from typing import Optional, Dict, Any
import psutil


class SuricataManager:
    """Manages Suricata IDS process and configuration."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Suricata Manager.
        
        Args:
            config: Configuration dictionary containing Suricata settings
        """
        self.config = config
        self.suricata_config = config.get('suricata', {})
        self.binary_path = self.suricata_config.get('binary_path', '/usr/bin/suricata')
        self.interface = self.suricata_config.get('interface', 'eth0')
        self.config_file = self.suricata_config.get('config_file', '/etc/suricata/suricata.yaml')
        self.eve_log = self.suricata_config.get('eve_log', '/var/log/suricata/eve.json')
        self.process: Optional[subprocess.Popen] = None
        self.pid: Optional[int] = None
        self.logger = logging.getLogger(__name__)
        
    def check_suricata_installed(self) -> bool:
        """
        Check if Suricata is installed on the system.
        
        Returns:
            True if Suricata is installed, False otherwise
        """
        try:
            # Try -V flag first (newer versions)
            result = subprocess.run(
                [self.binary_path, '-V'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                version_info = result.stdout.strip() if result.stdout else result.stderr.strip()
                self.logger.info(f"Suricata found: {version_info}")
                return True
            
            # Try --build-info as fallback
            result = subprocess.run(
                [self.binary_path, '--build-info'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                self.logger.info(f"Suricata found")
                return True
            
            return False
        except (FileNotFoundError, subprocess.TimeoutExpired) as e:
            self.logger.error(f"Suricata not found: {e}")
            return False
    
    def start(self) -> bool:
        """
        Start Suricata IDS process.
        
        Returns:
            True if started successfully, False otherwise
        """
        if self.is_running():
            self.logger.warning("Suricata is already running")
            return True
        
        try:
            # Build Suricata command
            cmd = [
                self.binary_path,
                '-c', self.config_file,
                '-i', self.interface,
                '--init-errors-fatal',
                '-v'
            ]
            
            self.logger.info(f"Starting Suricata with command: {' '.join(cmd)}")
            
            # Start Suricata process
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.pid = self.process.pid
            self.logger.info(f"Suricata started with PID: {self.pid}")
            
            # Wait a moment to ensure it started properly
            time.sleep(2)
            
            if self.is_running():
                self.logger.info("Suricata is running successfully")
                return True
            else:
                self.logger.error("Suricata failed to start")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to start Suricata: {e}")
            return False
    
    def stop(self) -> bool:
        """
        Stop Suricata IDS process.
        
        Returns:
            True if stopped successfully, False otherwise
        """
        if not self.is_running():
            self.logger.warning("Suricata is not running")
            return True
        
        try:
            if self.process:
                self.logger.info(f"Stopping Suricata (PID: {self.pid})")
                self.process.terminate()
                
                # Wait for graceful shutdown
                try:
                    self.process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    self.logger.warning("Suricata did not stop gracefully, forcing kill")
                    self.process.kill()
                    self.process.wait()
                
                self.process = None
                self.pid = None
                self.logger.info("Suricata stopped successfully")
                return True
            
            # Try to stop by PID if process object is not available
            if self.pid:
                os.kill(self.pid, signal.SIGTERM)
                time.sleep(2)
                self.pid = None
                return True
                
        except Exception as e:
            self.logger.error(f"Failed to stop Suricata: {e}")
            return False
        
        return True
    
    def restart(self) -> bool:
        """
        Restart Suricata IDS process.
        
        Returns:
            True if restarted successfully, False otherwise
        """
        self.logger.info("Restarting Suricata")
        self.stop()
        time.sleep(2)
        return self.start()
    
    def is_running(self) -> bool:
        """
        Check if Suricata process is running.
        
        Returns:
            True if running, False otherwise
        """
        if self.process:
            return self.process.poll() is None
        
        if self.pid:
            try:
                return psutil.pid_exists(self.pid)
            except Exception:
                return False
        
        # Check for any Suricata process
        for proc in psutil.process_iter(['name', 'cmdline']):
            try:
                if proc.info['name'] == 'suricata':
                    self.pid = proc.pid
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return False
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current status of Suricata process.
        
        Returns:
            Dictionary containing status information
        """
        status = {
            'running': self.is_running(),
            'pid': self.pid,
            'interface': self.interface,
            'config_file': self.config_file,
            'eve_log': self.eve_log
        }
        
        if self.is_running() and self.pid:
            try:
                proc = psutil.Process(self.pid)
                status['cpu_percent'] = proc.cpu_percent(interval=0.1)
                status['memory_mb'] = proc.memory_info().rss / 1024 / 1024
                status['uptime_seconds'] = time.time() - proc.create_time()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        return status
    
    def update_rules(self) -> bool:
        """
        Update Suricata rules using suricata-update.
        
        Returns:
            True if updated successfully, False otherwise
        """
        try:
            self.logger.info("Updating Suricata rules")
            result = subprocess.run(
                ['suricata-update'],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode == 0:
                self.logger.info("Suricata rules updated successfully")
                self.logger.info(result.stdout)
                return True
            else:
                self.logger.error(f"Failed to update rules: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error updating Suricata rules: {e}")
            return False
