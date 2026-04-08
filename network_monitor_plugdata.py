"""Network Monitor with PureData Integration for ASUS 4C network.

Monitors network using nmap and netstat, sends callbacks to PureData/plugdata
for audio visualization and blockcode NFT evolution.
"""

import subprocess
import json
import time
import socket
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path


class NetworkMonitorPlugdata:
    """Network monitoring with PureData/plugdata integration."""
    
    def __init__(self, 
                 target_network: str = "asus 4c",
                 plugdata_path: str = "~/Documents/plugdata"):
        """
        Initialize network monitor with PureData integration.
        
        Args:
            target_network: Network name to monitor (e.g., "asus 4c")
            plugdata_path: Path to plugdata installation
        """
        self.target_network = target_network
        self.plugdata_path = Path(plugdata_path)
        self.scan_results = []
        self.active_connections = []
        
        # OSC for PureData communication
        self.osc_host = "127.0.0.1"
        self.osc_port = 9000
        
        # Unison sync paths
        self.unison_enabled = False
        
        print(f"✓ Network Monitor initialized")
        print(f"  Target: {target_network}")
        print(f"  Plugdata: {plugdata_path}")
    
    def check_dependencies(self) -> Dict[str, bool]:
        """Check if required tools are installed."""
        tools = {}
        
        # Check nmap
        try:
            result = subprocess.run(['which', 'nmap'], 
                                  capture_output=True, text=True, timeout=2)
            tools['nmap'] = result.returncode == 0
        except:
            tools['nmap'] = False
        
        # Check netstat
        try:
            result = subprocess.run(['which', 'netstat'], 
                                  capture_output=True, text=True, timeout=2)
            tools['netstat'] = result.returncode == 0
        except:
            tools['netstat'] = False
        
        # Check unison
        try:
            result = subprocess.run(['which', 'unison'], 
                                  capture_output=True, text=True, timeout=2)
            tools['unison'] = result.returncode == 0
        except:
            tools['unison'] = False
        
        # Check plugdata
        tools['plugdata'] = self.plugdata_path.exists()
        
        return tools
    
    def get_network_interface_for_ssid(self, ssid: str) -> Optional[str]:
        """Get network interface name for a specific SSID."""
        try:
            # macOS: Get current WiFi SSID and interface
            result = subprocess.run(
                ['/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport', '-I'],
                capture_output=True, text=True, timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                current_ssid = None
                
                for line in lines:
                    if 'SSID:' in line and ':' in line:
                        current_ssid = line.split(':', 1)[1].strip()
                
                if current_ssid and ssid.lower() in current_ssid.lower():
                    return "en0"  # Default WiFi interface on macOS
            
            return None
        except Exception as e:
            print(f"Error getting interface: {e}")
            return None
    
    def nmap_scan_network(self, 
                         target: str = "192.168.1.0/24",
                         scan_type: str = "-sn") -> Dict[str, Any]:
        """
        Run nmap network scan.
        
        Args:
            target: IP range to scan (default: common home network)
            scan_type: nmap scan type (-sn for ping scan, -sV for service scan)
            
        Returns:
            Scan results dictionary
        """
        print(f"\n🔍 Running nmap scan on {target}...")
        
        try:
            cmd = ['nmap', scan_type, target, '-oX', '-']
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                # Parse nmap output
                output = result.stdout
                
                # Simple host extraction (would parse XML in production)
                hosts_up = output.count('Host is up')
                
                scan_result = {
                    "timestamp": datetime.now().isoformat(),
                    "target": target,
                    "scan_type": scan_type,
                    "hosts_found": hosts_up,
                    "raw_output": output[:1000],  # Truncate for storage
                    "status": "success"
                }
                
                print(f"  ✓ Scan complete: {hosts_up} hosts found")
                
                self.scan_results.append(scan_result)
                return scan_result
            else:
                return {
                    "status": "failed",
                    "error": result.stderr,
                    "timestamp": datetime.now().isoformat()
                }
        
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def netstat_active_connections(self) -> List[Dict[str, Any]]:
        """
        Get active network connections using netstat.
        
        Returns:
            List of active connection dictionaries
        """
        print(f"\n📡 Getting active connections via netstat...")
        
        try:
            # macOS/Linux netstat
            result = subprocess.run(
                ['netstat', '-an'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                connections = []
                
                for line in lines:
                    if 'ESTABLISHED' in line or 'LISTEN' in line:
                        parts = line.split()
                        if len(parts) >= 4:
                            connections.append({
                                "proto": parts[0] if len(parts) > 0 else "",
                                "local": parts[3] if len(parts) > 3 else "",
                                "remote": parts[4] if len(parts) > 4 else "",
                                "state": parts[5] if len(parts) > 5 else "",
                            })
                
                print(f"  ✓ Found {len(connections)} active connections")
                
                self.active_connections = connections
                return connections
            else:
                return []
        
        except Exception as e:
            print(f"  ✗ Netstat error: {e}")
            return []
    
    def send_to_plugdata(self, 
                        message_type: str, 
                        data: Dict[str, Any]) -> bool:
        """
        Send OSC message to PureData/plugdata.
        
        Args:
            message_type: Type of message (scan, connection, alert)
            data: Data payload
            
        Returns:
            True if sent successfully
        """
        try:
            # Format OSC message for PureData
            osc_message = {
                "address": f"/network/{message_type}",
                "args": [
                    data.get("hosts_found", 0),
                    data.get("timestamp", ""),
                    len(self.active_connections)
                ]
            }
            
            # In production, use python-osc library
            # from pythonosc import udp_client
            # client = udp_client.SimpleUDPClient(self.osc_host, self.osc_port)
            # client.send_message(osc_message["address"], osc_message["args"])
            
            print(f"  → PureData OSC: {osc_message['address']} {osc_message['args']}")
            
            return True
        
        except Exception as e:
            print(f"  ✗ Failed to send to PureData: {e}")
            return False
    
    def run_unison_sync(self, 
                       source: str,
                       destination: str) -> Dict[str, Any]:
        """
        Run unison file synchronization during network changes.
        
        Args:
            source: Source path
            destination: Destination path
            
        Returns:
            Sync result dictionary
        """
        if not self.unison_enabled:
            return {"status": "disabled"}
        
        print(f"\n🔄 Running unison sync...")
        print(f"  {source} ↔ {destination}")
        
        try:
            result = subprocess.run(
                ['unison', source, destination, '-batch', '-silent'],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                "status": "success" if result.returncode == 0 else "failed",
                "output": result.stdout,
                "timestamp": datetime.now().isoformat()
            }
        
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def monitor_network_continuous(self, 
                                   interval: int = 30,
                                   enable_unison: bool = False):
        """
        Continuously monitor network and send callbacks to PureData.
        
        Args:
            interval: Seconds between scans
            enable_unison: Enable unison sync on network changes
        """
        self.unison_enabled = enable_unison
        
        print("\n" + "="*80)
        print(f"Starting Continuous Network Monitor for '{self.target_network}'")
        print("="*80)
        
        # Check dependencies
        deps = self.check_dependencies()
        print("\nDependencies:")
        for tool, available in deps.items():
            status = "✓" if available else "✗"
            print(f"  {status} {tool}")
        
        if not deps['nmap']:
            print("\n⚠ Warning: nmap not found. Install with: brew install nmap")
        
        print(f"\nMonitoring interval: {interval} seconds")
        print("Press Ctrl+C to stop\n")
        
        scan_count = 0
        
        try:
            while True:
                scan_count += 1
                print(f"\n[Scan #{scan_count}] {datetime.now().strftime('%H:%M:%S')}")
                print("-"*80)
                
                # 1. Get active connections (netstat)
                connections = self.netstat_active_connections()
                
                # 2. Run network scan (nmap)
                if deps['nmap']:
                    scan = self.nmap_scan_network()
                    
                    # Send to PureData
                    self.send_to_plugdata("scan_complete", scan)
                
                # 3. Trigger unison sync on network change
                if enable_unison and scan_count > 1:
                    # Check if network state changed
                    if len(connections) != len(self.active_connections):
                        print("\n  Network change detected")
                        sync = self.run_unison_sync(
                            "~/blockcode",
                            "ssh://backup/RSN7C"  # Example destination
                        )
                        print(f"  Unison: {sync['status']}")
                
                # 4. Generate network report
                report = {
                    "scan_number": scan_count,
                    "timestamp": datetime.now().isoformat(),
                    "connections": len(connections),
                    "network": self.target_network
                }
                
                print(f"\n  Summary: {len(connections)} active connections")
                
                # Wait for next interval
                time.sleep(interval)
        
        except KeyboardInterrupt:
            print("\n\n✓ Monitoring stopped")
            print(f"  Total scans: {scan_count}")
            print(f"  Total results: {len(self.scan_results)}")
    
    def generate_puredata_patch(self) -> str:
        """
        Generate PureData patch code for receiving network callbacks.
        
        Returns:
            PureData patch as string
        """
        patch = """
#N canvas 0 0 800 600 12;

# Network Monitor Receiver for PureData/plugdata
# Receives OSC from Python network monitor

# OSC receive object
#X obj 50 50 netreceive 9000;
#X obj 50 80 oscparse;

# Parse network scan messages
#X obj 50 110 route /network/scan_complete;
#X obj 50 140 unpack f s f;

# hosts_found (float)
#X obj 50 170 f;
#X obj 50 200 print hosts_found;

# timestamp (symbol)
#X obj 150 170 s;
#X obj 150 200 print timestamp;

# connections (float)
#X obj 250 170 f;
#X obj 250 200 print connections;

# Convert to audio signal (hosts found → frequency)
#X obj 50 250 * 100;
#X obj 50 280 + 200;
#X obj 50 310 osc~;
#X obj 50 340 *~ 0.3;

# Output
#X obj 50 370 dac~;

# Connection count → filter resonance
#X obj 250 250 * 50;
#X obj 250 280 + 100;
#X obj 250 310 vcf~ 4;

# Connections
#X connect 0 0 1 0;
#X connect 1 0 2 0;
#X connect 2 0 3 0;
#X connect 3 0 4 0;
#X connect 3 1 5 0;
#X connect 3 2 6 0;
#X connect 4 0 7 0;
#X connect 5 0 8 0;
#X connect 6 0 9 0;
#X connect 7 0 10 0;
#X connect 10 0 11 0;
#X connect 11 0 12 0;
#X connect 12 0 13 0;
#X connect 13 0 14 0;

"""
        return patch
    
    def save_puredata_patch(self, filename: str = "network_monitor.pd"):
        """Save PureData patch to file."""
        patch_path = self.plugdata_path / filename
        patch_content = self.generate_puredata_patch()
        
        with open(patch_path, 'w') as f:
            f.write(patch_content)
        
        print(f"✓ PureData patch saved: {patch_path}")
        return patch_path


def create_network_monitor(network: str = "asus 4c") -> NetworkMonitorPlugdata:
    """Create network monitor instance."""
    return NetworkMonitorPlugdata(target_network=network)


if __name__ == "__main__":
    import sys
    
    # Create monitor
    monitor = create_network_monitor("asus 4c")
    
    # Check dependencies
    deps = monitor.check_dependencies()
    print("\nInstalled Tools:")
    for tool, available in deps.items():
        print(f"  {'✓' if available else '✗'} {tool}")
    
    if not deps['nmap']:
        print("\n⚠ Install nmap: brew install nmap")
    
    if not deps['unison']:
        print("⚠ Install unison: brew install unison")
    
    # Generate PureData patch
    print("\n" + "="*80)
    patch_path = monitor.save_puredata_patch()
    print(f"Open in plugdata: {patch_path}")
    print("="*80)
    
    # Check for command line args
    if "--monitor" in sys.argv:
        # Enable unison if requested
        enable_unison = "--unison" in sys.argv
        
        # Get interval
        interval = 30
        if "--interval" in sys.argv:
            idx = sys.argv.index("--interval")
            if idx + 1 < len(sys.argv):
                interval = int(sys.argv[idx + 1])
        
        # Start continuous monitoring
        monitor.monitor_network_continuous(
            interval=interval,
            enable_unison=enable_unison
        )
    else:
        # Single scan demo
        print("\nRunning single scan demo...")
        print("="*80)
        
        # Netstat
        connections = monitor.netstat_active_connections()
        
        # Nmap (if available)
        if deps['nmap']:
            scan = monitor.nmap_scan_network()
            monitor.send_to_plugdata("scan_complete", scan)
        
        print("\n" + "="*80)
        print("Demo complete!")
        print("="*80)
        print("\nTo run continuous monitoring:")
        print("  python network_monitor_plugdata.py --monitor")
        print("\nWith unison sync:")
        print("  python network_monitor_plugdata.py --monitor --unison")
        print("\nCustom interval (10 seconds):")
        print("  python network_monitor_plugdata.py --monitor --interval 10")
        print("\n" + "="*80)
