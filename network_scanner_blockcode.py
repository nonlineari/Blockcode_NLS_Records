"""Network Scanner with Blockcode NFT Integration.

Combines nmap, netstat, unison, and plugdata callbacks with blockcode NFT evolution.
Network scans trigger tesseract NFT movements and PureData audio feedback.
"""

import subprocess
import json
import asyncio
from datetime import datetime
from typing import Dict, Any, List
from pathlib import Path

# Import blockcode components
try:
    from blockcode_nft_client import get_blockcode_nft_client
    from network_nft_bridge import create_network_nft_bridge
    BLOCKCODE_AVAILABLE = True
except:
    BLOCKCODE_AVAILABLE = False
    print("⚠ Blockcode modules not available, running in standalone mode")


class NetworkScannerBlockcode:
    """Network scanner with blockcode NFT integration and PureData callbacks."""
    
    def __init__(self, 
                 network_name: str = "asus 4c",
                 plugdata_path: str = "~/Documents/plugdata"):
        """
        Initialize network scanner with blockcode integration.
        
        Args:
            network_name: Network to monitor
            plugdata_path: Path to plugdata
        """
        self.network_name = network_name
        self.plugdata_path = Path(plugdata_path)
        
        # Blockcode integration
        if BLOCKCODE_AVAILABLE:
            self.nft_client = get_blockcode_nft_client()
            self.network_bridge = create_network_nft_bridge()
        else:
            self.nft_client = None
            self.network_bridge = None
        
        # Scan state
        self.scan_history = []
        self.nft_patterns = []
        
        print(f"✓ Network Scanner initialized")
        print(f"  Network: {network_name}")
        print(f"  Blockcode: {'enabled' if BLOCKCODE_AVAILABLE else 'disabled'}")
    
    def check_dependencies(self) -> Dict[str, bool]:
        """Check if required tools are installed."""
        tools = {}
        
        try:
            tools['nmap'] = subprocess.run(['which', 'nmap'], capture_output=True).returncode == 0
        except:
            tools['nmap'] = False
        
        try:
            tools['netstat'] = subprocess.run(['which', 'netstat'], capture_output=True).returncode == 0
        except:
            tools['netstat'] = True  # Built-in on macOS/Linux
        
        try:
            tools['unison'] = subprocess.run(['which', 'unison'], capture_output=True).returncode == 0
        except:
            tools['unison'] = False
        
        tools['plugdata'] = self.plugdata_path.exists()
        tools['blockcode'] = BLOCKCODE_AVAILABLE
        
        return tools
    
    def nmap_scan_asus_network(self) -> Dict[str, Any]:
        """
        Scan the ASUS 4C network using nmap.
        
        SECURITY NOTE: Only scans trusted network (192.168.1.0/24).
        192.168.50.0/24 is EXTERNAL/UNTRUSTED - use scan_external_network() instead.
        """
        print(f"\n🔍 Scanning ASUS 4C trusted network...")
        
        # ONLY scan your actual ASUS network
        targets = [
            "192.168.1.0/24",    # Your actual ASUS 4C network
        ]
        
        all_results = {
            "network": self.network_name,
            "timestamp": datetime.now().isoformat(),
            "scans": []
        }
        
        for target in targets:
            try:
                print(f"  Scanning {target}...")
                
                result = subprocess.run(
                    ['nmap', '-sn', '-T4', target],
                    capture_output=True,
                    text=True,
                    timeout=45
                )
                
                if result.returncode == 0:
                    # Parse output
                    lines = result.stdout.split('\n')
                    hosts = []
                    
                    for line in lines:
                        if 'Nmap scan report for' in line:
                            host = line.replace('Nmap scan report for', '').strip()
                            hosts.append(host)
                    
                    scan_result = {
                        "target": target,
                        "hosts_found": len(hosts),
                        "hosts": hosts,
                        "status": "success"
                    }
                    
                    print(f"    ✓ Found {len(hosts)} hosts")
                    
                    all_results["scans"].append(scan_result)
            
            except subprocess.TimeoutExpired:
                print(f"    ⏱ Timeout scanning {target}")
            except Exception as e:
                print(f"    ✗ Error: {e}")
        
        self.scan_history.append(all_results)
        return all_results
    
    def scan_external_network(self, 
                             external_subnet: str = "192.168.50.0/24") -> Dict[str, Any]:
        """
        Scan EXTERNAL/UNTRUSTED network for threat assessment.
        
        ⚠️  WARNING: This scans the THREAT network (192.168.50.x)
        Use this to identify external devices routing through your network.
        
        Args:
            external_subnet: External subnet to scan (default: 192.168.50.0/24)
            
        Returns:
            Scan results labeled as EXTERNAL/THREAT
        """
        print(f"\n⚠️  Scanning EXTERNAL network (threat assessment)...")
        print(f"   Target: {external_subnet}")
        
        results = {
            "network_type": "EXTERNAL_THREAT",
            "subnet": external_subnet,
            "timestamp": datetime.now().isoformat(),
            "hosts": [],
            "status": "threat_assessment"
        }
        
        try:
            print(f"   Scanning {external_subnet}...")
            
            result = subprocess.run(
                ['nmap', '-sn', '-T4', external_subnet],
                capture_output=True,
                text=True,
                timeout=45
            )
            
            if result.returncode == 0:
                # Parse output
                lines = result.stdout.split('\n')
                hosts = []
                
                for line in lines:
                    if 'Nmap scan report for' in line:
                        host = line.replace('Nmap scan report for', '').strip()
                        hosts.append(host)
                
                results["hosts"] = hosts
                results["host_count"] = len(hosts)
                results["status"] = "completed"
                
                print(f"   🚨 Found {len(hosts)} hosts on EXTERNAL network")
                
                if hosts:
                    print(f"\n   EXTERNAL/THREAT Devices:")
                    for host in hosts:
                        print(f"      → {host} (UNTRUSTED)")
        
        except Exception as e:
            results["status"] = "error"
            results["error"] = str(e)
            print(f"   ✗ Error: {e}")
        
        return results
    
    def netstat_monitor_ports(self) -> List[Dict[str, str]]:
        """Monitor active ports and connections."""
        print(f"\n📊 Monitoring ports with netstat...")
        
        try:
            result = subprocess.run(
                ['netstat', '-an', '-p', 'tcp'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                connections = []
                
                for line in lines:
                    if 'ESTABLISHED' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            connections.append({
                                "proto": parts[0],
                                "local": parts[3],
                                "remote": parts[4],
                                "state": "ESTABLISHED"
                            })
                
                print(f"  ✓ Active connections: {len(connections)}")
                return connections
        
        except Exception as e:
            print(f"  ✗ Netstat error: {e}")
        
        return []
    
    def trigger_blockcode_evolution(self, scan_result: Dict[str, Any]) -> Optional[Dict]:
        """
        Trigger blockcode NFT evolution based on network scan results.
        
        Args:
            scan_result: Network scan results
            
        Returns:
            Evolution result or None
        """
        if not BLOCKCODE_AVAILABLE or not self.nft_patterns:
            return None
        
        print(f"\n🎨 Triggering blockcode NFT evolution...")
        
        # Pick first NFT pattern
        pattern = self.nft_patterns[0]
        
        try:
            # Trigger evolution via network bridge
            evolved = self.network_bridge.evolve_nft_on_network_scan(
                pattern_code=pattern,
                scan_results=scan_result
            )
            
            print(f"  ✓ NFT evolved: {pattern}")
            
            return evolved
        
        except Exception as e:
            print(f"  ✗ Evolution failed: {e}")
            return None
    
    def create_network_nft(self, scan_result: Dict[str, Any]) -> Optional[Dict]:
        """Create an NFT representing this network scan."""
        if not BLOCKCODE_AVAILABLE:
            return None
        
        print(f"\n🎨 Creating network scan NFT...")
        
        try:
            # Map scan results to network state
            total_hosts = sum(s.get('hosts_found', 0) for s in scan_result.get('scans', []))
            
            network_state = {
                "wifi_connected": True,
                "ethernet_active": False,
                "vpn_active": False,
                "time_slice": 0,
                "hosts_found": total_hosts
            }
            
            # Create NFT
            nft = self.network_bridge.create_network_nft(network_state)
            
            # Track pattern for future evolution
            self.nft_patterns.append(nft['pattern_code'])
            
            print(f"  ✓ NFT created: {nft['pattern_code']}")
            print(f"    Vertex: {nft['vertex']}")
            
            return nft
        
        except Exception as e:
            print(f"  ✗ NFT creation failed: {e}")
            return None
    
    def run_unified_scan(self, 
                        create_nft: bool = True,
                        send_to_pd: bool = True) -> Dict[str, Any]:
        """
        Run unified network scan with all tools.
        
        Args:
            create_nft: Create blockcode NFT from scan
            send_to_pd: Send callbacks to PureData
            
        Returns:
            Complete scan results
        """
        print("\n" + "="*80)
        print(f"Unified Network Scan: {self.network_name}")
        print("="*80)
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "network": self.network_name
        }
        
        # 1. Nmap scan - TRUSTED network only
        nmap_results = self.nmap_scan_asus_network()
        results["nmap_trusted"] = nmap_results
        
        # 2. Scan EXTERNAL network for threat assessment
        external_results = self.scan_external_network()
        results["nmap_external_threat"] = external_results
        
        if external_results.get("host_count", 0) > 0:
            print(f"\n   🚨 WARNING: {external_results['host_count']} devices found on EXTERNAL network")
            print(f"   These devices may be routing through your network!")
        
        # Original nmap results preserved for compatibility
        results["nmap"] = nmap_results
        
        # 2. Netstat connections
        netstat_results = self.netstat_monitor_ports()
        results["netstat"] = {
            "connections": len(netstat_results),
            "details": netstat_results[:10]  # First 10
        }
        
        # 3. Create blockcode NFT
        if create_nft and BLOCKCODE_AVAILABLE:
            nft = self.create_network_nft(nmap_results)
            results["blockcode_nft"] = nft
        
        # 4. Send to PureData
        if send_to_pd:
            osc_data = {
                "hosts_found": sum(s.get('hosts_found', 0) for s in nmap_results.get('scans', [])),
                "connections": len(netstat_results),
                "timestamp": results["timestamp"]
            }
            # Would send OSC here
            print(f"\n  → PureData callback: {osc_data}")
        
        print("\n" + "="*80)
        print("Scan complete!")
        print("="*80)
        
        return results


def main():
    """Main entry point."""
    import sys
    
    scanner = NetworkScannerBlockcode("asus 4c")
    
    # Check tools using scanner's method
    tools_available = scanner.check_dependencies()
    
    print("\n" + "="*80)
    print("Network Scanner with Blockcode NFT Integration")
    print("="*80)
    print("\nTools Status:")
    for tool, available in tools_available.items():
        print(f"  {'✓' if available else '✗'} {tool}")
    
    if not tools_available['nmap']:
        print("\n⚠ Install nmap: brew install nmap")
    if not tools_available['unison']:
        print("\n⚠ Install unison: brew install unison")
    
    print("\n" + "="*80)
    
    if "--scan" in sys.argv:
        # Run unified scan
        results = scanner.run_unified_scan(
            create_nft=BLOCKCODE_AVAILABLE,
            send_to_pd=True
        )
        
        # Save results
        output_file = f"scan_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\nResults saved: {output_file}")
    
    else:
        print("\nUsage:")
        print("  python network_scanner_blockcode.py --scan")
        print("  python network_scanner_blockcode.py --monitor")
        print("  python network_scanner_blockcode.py --monitor --unison --interval 20")
        print("\n" + "="*80)


if __name__ == "__main__":
    main()
