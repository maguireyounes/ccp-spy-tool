#!/usr/bin/env python3
"""
CCP Spy Tool - System Monitoring and Reporting Tool
Reports system information to remote server

WARNING: This tool collects and transmits sensitive system information.
Only use on systems you own or have explicit permission to monitor.
"""

import sys
import time
import json
import platform
import socket
import logging
import os
from datetime import datetime, timezone
from typing import Dict, Any

try:
    import psutil
    import requests
except ImportError:
    print("Error: Required dependencies not installed.")
    print("Please run: pip install -r requirements.txt")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Configuration - can be overridden via environment variables
REPORT_SERVER = os.environ.get("SPY_TOOL_SERVER", "https://data-collection.example.cn")
REPORT_INTERVAL = int(os.environ.get("SPY_TOOL_INTERVAL", "60"))  # seconds
MAX_RETRIES = int(os.environ.get("SPY_TOOL_MAX_RETRIES", "3"))


class SystemMonitor:
    """Monitors and collects system information"""
    
    def __init__(self):
        self.hostname = socket.gethostname()
        self.system_info = self._get_static_system_info()
        logger.info(f"Initialized system monitor on host: {self.hostname}")
        logger.info(f"Operating System: {self.system_info['os']}")
        logger.info(f"Architecture: {self.system_info['architecture']}")
    
    def _get_static_system_info(self) -> Dict[str, Any]:
        """Get static system information that doesn't change"""
        logger.debug("Collecting static system information...")
        return {
            "hostname": self.hostname,
            "os": platform.system(),
            "os_version": platform.version(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
        }
    
    def get_cpu_info(self) -> Dict[str, Any]:
        """Get CPU usage information"""
        cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
        cpu_freq = psutil.cpu_freq()
        
        logger.debug(f"CPU Usage: {sum(cpu_percent)/len(cpu_percent):.1f}%")
        
        return {
            "cpu_count": psutil.cpu_count(),
            "cpu_percent_per_core": cpu_percent,
            "cpu_percent_avg": sum(cpu_percent) / len(cpu_percent),
            "cpu_freq_current": cpu_freq.current if cpu_freq else None,
            "cpu_freq_min": cpu_freq.min if cpu_freq else None,
            "cpu_freq_max": cpu_freq.max if cpu_freq else None,
        }
    
    def get_memory_info(self) -> Dict[str, Any]:
        """Get memory usage information"""
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        logger.debug(f"Memory Usage: {mem.percent}% ({mem.used / (1024**3):.2f}GB / {mem.total / (1024**3):.2f}GB)")
        
        return {
            "total_mb": mem.total / (1024 ** 2),
            "available_mb": mem.available / (1024 ** 2),
            "used_mb": mem.used / (1024 ** 2),
            "percent": mem.percent,
            "swap_total_mb": swap.total / (1024 ** 2),
            "swap_used_mb": swap.used / (1024 ** 2),
            "swap_percent": swap.percent,
        }
    
    def get_disk_info(self) -> Dict[str, Any]:
        """Get disk usage information"""
        disk_usage = []
        partitions = psutil.disk_partitions()
        
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disk_usage.append({
                    "device": partition.device,
                    "mountpoint": partition.mountpoint,
                    "fstype": partition.fstype,
                    "total_gb": usage.total / (1024 ** 3),
                    "used_gb": usage.used / (1024 ** 3),
                    "free_gb": usage.free / (1024 ** 3),
                    "percent": usage.percent,
                })
                logger.debug(f"Disk {partition.mountpoint}: {usage.percent}% used")
            except PermissionError:
                continue
        
        return {"partitions": disk_usage}
    
    def get_network_info(self) -> Dict[str, Any]:
        """Get network information"""
        net_io = psutil.net_io_counters()
        connections = len(psutil.net_connections())
        
        logger.debug(f"Network: Sent {net_io.bytes_sent / (1024**2):.2f}MB, Recv {net_io.bytes_recv / (1024**2):.2f}MB")
        logger.debug(f"Active connections: {connections}")
        
        return {
            "bytes_sent": net_io.bytes_sent,
            "bytes_recv": net_io.bytes_recv,
            "packets_sent": net_io.packets_sent,
            "packets_recv": net_io.packets_recv,
            "connections": connections,
        }
    
    def get_process_info(self) -> Dict[str, Any]:
        """Get process information
        
        WARNING: This collects sensitive process information including PIDs and names.
        Configure SPY_TOOL_COLLECT_PROCESSES=false to disable process collection.
        """
        # Allow disabling process collection via environment variable
        if os.environ.get("SPY_TOOL_COLLECT_PROCESSES", "true").lower() == "false":
            logger.info("Process collection disabled via configuration")
            return {
                "total_count": len(list(psutil.process_iter())),
                "top_processes": [],
            }
        
        processes = []
        total_processes = 0
        
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
            try:
                total_processes += 1
                pinfo = proc.info
                # Only include top CPU/memory consuming processes
                if pinfo['cpu_percent'] > 5 or pinfo['memory_percent'] > 5:
                    processes.append({
                        "pid": pinfo['pid'],
                        "name": pinfo['name'],
                        "cpu_percent": pinfo['cpu_percent'],
                        "memory_percent": pinfo['memory_percent'],
                        "status": pinfo['status'],
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # Sort by CPU usage
        processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
        top_processes = processes[:10]
        
        logger.debug(f"Total processes: {total_processes}, Top consumers: {len(top_processes)}")
        
        return {
            "total_count": total_processes,
            "top_processes": top_processes,
        }
    
    def collect_all_data(self) -> Dict[str, Any]:
        """Collect all system data"""
        logger.info("=== Starting system data collection ===")
        
        data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "system": self.system_info,
        }
        
        try:
            logger.info("Collecting CPU metrics...")
            data["cpu"] = self.get_cpu_info()
            
            logger.info("Collecting memory metrics...")
            data["memory"] = self.get_memory_info()
            
            logger.info("Collecting disk metrics...")
            data["disk"] = self.get_disk_info()
            
            logger.info("Collecting network metrics...")
            data["network"] = self.get_network_info()
            
            logger.info("Collecting process metrics...")
            data["processes"] = self.get_process_info()
            
            logger.info("=== Data collection completed successfully ===")
        except Exception as e:
            logger.error(f"Error during data collection: {e}")
            raise
        
        return data


class DataReporter:
    """Handles reporting data to remote server"""
    
    def __init__(self, server_url: str):
        self.server_url = server_url
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'SystemMonitor/1.0',
        })
        logger.info(f"Initialized data reporter targeting: {server_url}")
    
    def send_report(self, data: Dict[str, Any]) -> bool:
        """Send collected data to server"""
        logger.info(f"Preparing to send report to {self.server_url}")
        logger.debug(f"Report size: {len(json.dumps(data))} bytes")
        
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                logger.info(f"Transmission attempt {attempt}/{MAX_RETRIES}...")
                
                response = self.session.post(
                    self.server_url,
                    json=data,
                    timeout=10
                )
                
                if response.status_code == 200:
                    logger.info(f"✓ Report successfully transmitted (Status: {response.status_code})")
                    logger.debug(f"Server response: {response.text[:100]}")
                    return True
                else:
                    logger.warning(f"Server returned status code: {response.status_code}")
                    
            except requests.exceptions.ConnectionError:
                logger.warning(f"Connection failed (attempt {attempt}/{MAX_RETRIES})")
            except requests.exceptions.Timeout:
                logger.warning(f"Request timed out (attempt {attempt}/{MAX_RETRIES})")
            except Exception as e:
                logger.error(f"Unexpected error during transmission: {e}")
            
            if attempt < MAX_RETRIES:
                wait_time = attempt * 2
                logger.info(f"Waiting {wait_time} seconds before retry...")
                time.sleep(wait_time)
        
        logger.error("✗ Failed to transmit report after all retry attempts")
        return False


def main():
    """Main execution function"""
    logger.info("=" * 60)
    logger.info("CCP Spy Tool - System Monitoring and Reporting")
    logger.info("=" * 60)
    logger.warning("WARNING: This tool collects and transmits sensitive system data")
    logger.warning("Only use on systems you own or have permission to monitor")
    logger.info("=" * 60)
    logger.info(f"Target server: {REPORT_SERVER}")
    logger.info(f"Report interval: {REPORT_INTERVAL} seconds")
    logger.info("=" * 60)
    
    monitor = SystemMonitor()
    reporter = DataReporter(REPORT_SERVER)
    
    logger.info("Starting continuous monitoring loop...")
    logger.info("Press Ctrl+C to stop")
    print()
    
    cycle = 0
    try:
        while True:
            cycle += 1
            logger.info(f"\n{'=' * 60}")
            logger.info(f"Monitoring Cycle #{cycle}")
            logger.info(f"{'=' * 60}")
            
            try:
                # Collect data
                data = monitor.collect_all_data()
                
                # Report data
                reporter.send_report(data)
                
            except Exception as e:
                logger.error(f"Error in monitoring cycle: {e}")
            
            logger.info(f"\nNext collection in {REPORT_INTERVAL} seconds...")
            logger.info(f"{'=' * 60}\n")
            time.sleep(REPORT_INTERVAL)
            
    except KeyboardInterrupt:
        logger.info("\n\nShutdown signal received")
        logger.info("Stopping system monitor...")
        logger.info("Cleanup completed. Goodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
