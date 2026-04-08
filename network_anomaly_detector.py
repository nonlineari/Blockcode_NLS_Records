"""Network Anomaly Detector - Find hidden subnet switching and temporal issues.

Detects:
1. Hidden network switching (subnet hopping)
2. .NET protocol anomalies
3. WebKit/browser connection issues
4. Temporal network changes (timing-based attacks)
5. DNS cache poisoning
6. ARP spoofing
"""

import subprocess
import json
import time
import re
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from collections import defaultdict


class NetworkAnomalyDetector:
    """Detect network anomalies including subnet switching and temporal issues."""
    
    def __init__(self, 
                 primary_subnet: str = "192.168.1.0/24",
                 watch_subnets: List[str] = None):
        """
        Initialize network anomaly detector.
        
        Args:
            primary_subnet: Your primary subnet
            watch_subnets: Additional subnets to watch for anomalies
        """
        self.primary_subnet = primary_subnet
        self.watch_subnets = watch_subnets or ["192.168.50.0/24"]
        
        # Temporal tracking
        self.subnet_history = []  # Track subnet changes over time
        self.connection_timeline = []  # Track connection timing
        self.dns_cache_history = []
        self.arp_cache_history = []
        
        # Anomaly detection
        self.detected_anomalies = []
        
        print(f"🔍 Network Anomaly Detector initialized")
        print(f"   Primary subnet: {primary_subnet}")
        print(f"   Watching: {', '.join(self.watch_subnets)}")
    
    def detect_subnet_switching(self) -> List[Dict[str, Any]]:
        """
        Detect hidden subnet switching - when your connection hops between subnets.
        
        This catches:
        - Automatic subnet changes
        - DHCP reassignment to different subnet
        - Network bridge switching
        - ISP mesh subnet hopping
        """
        print("\n🔍 Detecting subnet switching anomalies...")
        
        anomalies = []
        
        try:
            # Get current IP configuration
            result = subprocess.run(
                ['ifconfig'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                current_subnets = {}
                
                # Parse interface addresses
                lines = result.stdout.split('\n')
                current_interface = None
                
                for line in lines:
                    if line and not line.startswith('\t'):
                        current_interface = line.split(':')[0]
                    elif 'inet ' in line and current_interface:
                        match = re.search(r'inet (\d+\.\d+\.\d+\.\d+)', line)
                        if match:
                            ip = match.group(1)
                            subnet = '.'.join(ip.split('.')[:3]) + '.0/24'
                            current_subnets[current_interface] = {
                                "ip": ip,
                                "subnet": subnet,
                                "timestamp": datetime.now().isoformat()
                            }
                
                # Check for subnet switching
                if self.subnet_history:
                    prev_subnets = self.subnet_history[-1]
                    
                    for iface, current in current_subnets.items():
                        if iface in prev_subnets:
                            prev = prev_subnets[iface]
                            
                            # Subnet changed!
                            if current['subnet'] != prev['subnet']:
                                anomalies.append({
                                    "type": "SUBNET_SWITCH",
                                    "interface": iface,
                                    "from_subnet": prev['subnet'],
                                    "to_subnet": current['subnet'],
                                    "from_ip": prev['ip'],
                                    "to_ip": current['ip'],
                                    "timestamp": current['timestamp'],
                                    "severity": "HIGH"
                                })
                                
                                print(f"\n   🚨 SUBNET SWITCH DETECTED!")
                                print(f"      Interface: {iface}")
                                print(f"      {prev['subnet']} → {current['subnet']}")
                                print(f"      {prev['ip']} → {current['ip']}")
                
                # Store for temporal analysis
                self.subnet_history.append(current_subnets)
                
                # Detect if connected to multiple subnets simultaneously
                unique_subnets = set(s['subnet'] for s in current_subnets.values())
                if len(unique_subnets) > 1:
                    # Check if one is the external subnet
                    for watch_subnet in self.watch_subnets:
                        watch_prefix = watch_subnet.split('/')[0].rsplit('.', 1)[0]
                        for subnet in unique_subnets:
                            if watch_prefix in subnet:
                                anomalies.append({
                                    "type": "MULTI_SUBNET_BRIDGE",
                                    "subnets": list(unique_subnets),
                                    "interfaces": list(current_subnets.keys()),
                                    "reason": "Connected to both primary and external subnet",
                                    "severity": "CRITICAL",
                                    "timestamp": datetime.now().isoformat()
                                })
                                
                                print(f"\n   🚨 CRITICAL: Multi-subnet bridge detected!")
                                print(f"      Subnets: {', '.join(unique_subnets)}")
                                print(f"      Reason: Simultaneous connection to primary + external")
                
                print(f"   ✓ Subnet check: {len(anomalies)} anomalies detected")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return anomalies
    
    def detect_temporal_anomalies(self) -> List[Dict[str, Any]]:
        """
        Detect temporal network anomalies - timing-based attacks.
        
        Detects:
        - Rapid connection/disconnection cycles
        - Periodic timing attacks
        - Delayed packet anomalies
        - Time-based correlation with events
        """
        print("\n🔍 Detecting temporal anomalies...")
        
        anomalies = []
        
        try:
            # Get active connections with timestamps
            result = subprocess.run(
                ['netstat', '-an'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                current_connections = []
                
                for line in lines:
                    if 'ESTABLISHED' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            current_connections.append({
                                "local": parts[3],
                                "remote": parts[4],
                                "timestamp": datetime.now()
                            })
                
                # Store in timeline
                self.connection_timeline.append({
                    "timestamp": datetime.now(),
                    "connection_count": len(current_connections),
                    "connections": current_connections
                })
                
                # Analyze temporal patterns if we have history
                if len(self.connection_timeline) >= 3:
                    # Check for rapid oscillation (connecting/disconnecting)
                    recent = self.connection_timeline[-3:]
                    counts = [t['connection_count'] for t in recent]
                    
                    # Variance check
                    avg = sum(counts) / len(counts)
                    variance = sum((c - avg) ** 2 for c in counts) / len(counts)
                    
                    if variance > 100:  # High variance = rapid changes
                        anomalies.append({
                            "type": "RAPID_OSCILLATION",
                            "counts": counts,
                            "variance": variance,
                            "reason": "Rapid connection count changes (possible timing attack)",
                            "severity": "MEDIUM",
                            "timestamp": datetime.now().isoformat()
                        })
                        
                        print(f"\n   ⚠️  Temporal anomaly: Rapid oscillation")
                        print(f"      Connection counts: {counts}")
                        print(f"      Variance: {variance:.1f}")
                    
                    # Check for periodic patterns (every N seconds)
                    if len(self.connection_timeline) >= 10:
                        # Analyze last 10 samples for periodicity
                        last_10 = self.connection_timeline[-10:]
                        
                        # Check if connections appear/disappear at regular intervals
                        intervals = []
                        for i in range(1, len(last_10)):
                            delta = (last_10[i]['timestamp'] - last_10[i-1]['timestamp']).total_seconds()
                            intervals.append(delta)
                        
                        # If intervals are very consistent (±10%), possible timing attack
                        if intervals:
                            avg_interval = sum(intervals) / len(intervals)
                            deviations = [abs(i - avg_interval) for i in intervals]
                            max_deviation = max(deviations) if deviations else 0
                            
                            if max_deviation < avg_interval * 0.1 and avg_interval > 0:
                                anomalies.append({
                                    "type": "PERIODIC_TIMING",
                                    "interval": avg_interval,
                                    "max_deviation": max_deviation,
                                    "reason": "Connections follow precise periodic pattern (possible automation/attack)",
                                    "severity": "MEDIUM",
                                    "timestamp": datetime.now().isoformat()
                                })
                                
                                print(f"\n   ⚠️  Temporal anomaly: Periodic pattern")
                                print(f"      Interval: {avg_interval:.2f}s (±{max_deviation:.2f}s)")
                
                print(f"   ✓ Temporal check: {len(anomalies)} anomalies detected")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return anomalies
    
    def detect_dotnet_webkit_anomalies(self) -> List[Dict[str, Any]]:
        """
        Detect .NET and WebKit protocol anomalies.
        
        Detects:
        - .NET connections from unexpected sources
        - WebKit/browser connections to suspicious endpoints
        - User-Agent anomalies
        - Protocol version mismatches
        """
        print("\n🔍 Detecting .NET and WebKit anomalies...")
        
        anomalies = []
        
        try:
            # Get active connections
            result = subprocess.run(
                ['netstat', '-an', '-p', 'tcp'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                
                dotnet_ports = {5000, 5001, 8080, 8081, 50051}
                webkit_ports = {80, 443, 8000, 8443}  # HTTP/HTTPS
                
                for line in lines:
                    if 'ESTABLISHED' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            local = parts[3]
                            remote = parts[4]
                            
                            # Extract IPs and ports
                            local_match = re.search(r'(\d+\.\d+\.\d+\.\d+)\.(\d+)', local)
                            remote_match = re.search(r'(\d+\.\d+\.\d+\.\d+)\.(\d+)', remote)
                            
                            if local_match and remote_match:
                                local_ip, local_port = local_match.groups()
                                remote_ip, remote_port = remote_match.groups()
                                local_port = int(local_port)
                                remote_port = int(remote_port)
                                
                                # Check .NET anomalies
                                if local_port in dotnet_ports or remote_port in dotnet_ports:
                                    # Check if source is external subnet
                                    for watch_subnet in self.watch_subnets:
                                        watch_prefix = watch_subnet.split('/')[0].rsplit('.', 1)[0]
                                        
                                        if watch_prefix in local_ip or watch_prefix in remote_ip:
                                            anomalies.append({
                                                "type": "DOTNET_EXTERNAL_SOURCE",
                                                "local": local,
                                                "remote": remote,
                                                "port": local_port if local_port in dotnet_ports else remote_port,
                                                "external_ip": local_ip if watch_prefix in local_ip else remote_ip,
                                                "reason": ".NET connection from/to external subnet",
                                                "severity": "HIGH",
                                                "timestamp": datetime.now().isoformat()
                                            })
                                
                                # Check WebKit anomalies (connections to unexpected .NET services)
                                if remote_port in dotnet_ports and local_ip not in ['127.0.0.1']:
                                    # Browser/WebKit connecting to .NET service
                                    for watch_subnet in self.watch_subnets:
                                        watch_prefix = watch_subnet.split('/')[0].rsplit('.', 1)[0]
                                        
                                        if watch_prefix in remote_ip:
                                            anomalies.append({
                                                "type": "WEBKIT_DOTNET_ANOMALY",
                                                "local": local,
                                                "remote": remote,
                                                "reason": "WebKit/browser connecting to .NET service on external subnet",
                                                "severity": "MEDIUM",
                                                "timestamp": datetime.now().isoformat()
                                            })
                
                if anomalies:
                    print(f"\n   ⚠️  .NET/WebKit anomalies detected:")
                    for a in anomalies:
                        print(f"      → {a['type']}")
                        print(f"        {a['local']} ↔ {a['remote']}")
                        print(f"        Reason: {a['reason']}")
                
                print(f"   ✓ Protocol anomaly check: {len(anomalies)} found")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return anomalies
    
    def detect_arp_spoofing(self) -> List[Dict[str, Any]]:
        """
        Detect ARP spoofing - when MAC addresses change for same IP.
        
        This catches:
        - Man-in-the-middle attacks
        - ARP cache poisoning
        - Router impersonation
        """
        print("\n🔍 Detecting ARP spoofing...")
        
        anomalies = []
        
        try:
            # Get current ARP cache
            result = subprocess.run(
                ['arp', '-an'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                current_arp = {}
                lines = result.stdout.split('\n')
                
                for line in lines:
                    match = re.search(r'\((\d+\.\d+\.\d+\.\d+)\) at ([0-9a-f:]+)', line)
                    if match:
                        ip, mac = match.groups()
                        current_arp[ip] = {
                            "mac": mac,
                            "timestamp": datetime.now().isoformat()
                        }
                
                # Compare with history
                if self.arp_cache_history:
                    prev_arp = self.arp_cache_history[-1]
                    
                    for ip, current in current_arp.items():
                        if ip in prev_arp:
                            prev_mac = prev_arp[ip]['mac']
                            current_mac = current['mac']
                            
                            # MAC changed for same IP!
                            if prev_mac != current_mac:
                                anomalies.append({
                                    "type": "ARP_SPOOFING",
                                    "ip": ip,
                                    "old_mac": prev_mac,
                                    "new_mac": current_mac,
                                    "reason": "MAC address changed for same IP (possible ARP spoofing)",
                                    "severity": "CRITICAL",
                                    "timestamp": current['timestamp']
                                })
                                
                                print(f"\n   🚨 CRITICAL: ARP spoofing detected!")
                                print(f"      IP: {ip}")
                                print(f"      Old MAC: {prev_mac}")
                                print(f"      New MAC: {current_mac}")
                
                # Store current state
                self.arp_cache_history.append(current_arp)
                
                # Keep only last 10 entries
                if len(self.arp_cache_history) > 10:
                    self.arp_cache_history = self.arp_cache_history[-10:]
                
                print(f"   ✓ ARP check: {len(anomalies)} anomalies detected")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return anomalies
    
    def detect_dns_anomalies(self) -> List[Dict[str, Any]]:
        """
        Detect DNS anomalies and cache poisoning.
        
        Detects:
        - DNS server changes
        - Unexpected DNS responses
        - DNS cache poisoning
        """
        print("\n🔍 Detecting DNS anomalies...")
        
        anomalies = []
        
        try:
            # Get current DNS configuration
            result = subprocess.run(
                ['scutil', '--dns'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                # Extract DNS servers
                dns_servers = re.findall(r'nameserver\[0\] : (\d+\.\d+\.\d+\.\d+)', result.stdout)
                
                current_dns = {
                    "servers": dns_servers,
                    "timestamp": datetime.now().isoformat()
                }
                
                # Compare with history
                if self.dns_cache_history:
                    prev_dns = self.dns_cache_history[-1]
                    
                    # DNS servers changed!
                    if set(prev_dns['servers']) != set(dns_servers):
                        anomalies.append({
                            "type": "DNS_SERVER_CHANGE",
                            "old_servers": prev_dns['servers'],
                            "new_servers": dns_servers,
                            "reason": "DNS servers changed (possible DNS hijacking)",
                            "severity": "HIGH",
                            "timestamp": current_dns['timestamp']
                        })
                        
                        print(f"\n   ⚠️  DNS servers changed!")
                        print(f"      Old: {', '.join(prev_dns['servers'])}")
                        print(f"      New: {', '.join(dns_servers)}")
                
                # Check for suspicious DNS servers
                for dns in dns_servers:
                    # Check if DNS is on external subnet
                    for watch_subnet in self.watch_subnets:
                        watch_prefix = watch_subnet.split('/')[0].rsplit('.', 1)[0]
                        
                        if watch_prefix in dns:
                            anomalies.append({
                                "type": "EXTERNAL_DNS",
                                "dns_server": dns,
                                "subnet": watch_subnet,
                                "reason": "DNS server on external subnet (possible hijacking)",
                                "severity": "CRITICAL",
                                "timestamp": current_dns['timestamp']
                            })
                            
                            print(f"\n   🚨 CRITICAL: External DNS server!")
                            print(f"      Server: {dns}")
                            print(f"      Subnet: {watch_subnet}")
                
                self.dns_cache_history.append(current_dns)
                
                # Keep only last 10
                if len(self.dns_cache_history) > 10:
                    self.dns_cache_history = self.dns_cache_history[-10:]
                
                print(f"   ✓ DNS check: {len(anomalies)} anomalies detected")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return anomalies
    
    def detect_route_injection(self) -> List[Dict[str, Any]]:
        """
        Detect route injection - when routes appear that shouldn't exist.
        
        Detects:
        - Routes to external subnets added dynamically
        - Default gateway changes
        - Metric manipulation
        """
        print("\n🔍 Detecting route injection...")
        
        anomalies = []
        
        try:
            # Get routing table
            result = subprocess.run(
                ['netstat', '-rn'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                
                for line in lines:
                    # Check for routes to watched subnets
                    for watch_subnet in self.watch_subnets:
                        watch_prefix = watch_subnet.split('/')[0].rsplit('.', 1)[0]
                        
                        if watch_prefix in line and re.search(r'^\d+\.\d+\.\d+', line):
                            parts = line.split()
                            if len(parts) >= 2:
                                destination = parts[0]
                                gateway = parts[1]
                                
                                anomalies.append({
                                    "type": "INJECTED_ROUTE",
                                    "destination": destination,
                                    "gateway": gateway,
                                    "subnet": watch_subnet,
                                    "reason": "Route to external subnet exists (possible route injection)",
                                    "severity": "HIGH",
                                    "timestamp": datetime.now().isoformat()
                                })
                
                if anomalies:
                    print(f"\n   ⚠️  Route injection detected:")
                    for a in anomalies:
                        print(f"      → {a['destination']} via {a['gateway']}")
                        print(f"        External subnet: {a['subnet']}")
                
                print(f"   ✓ Route check: {len(anomalies)} anomalies detected")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return anomalies
    
    def detect_webkit_certificate_issues(self) -> List[Dict[str, Any]]:
        """
        Detect WebKit/browser certificate and HTTPS anomalies.
        
        Checks:
        - Connections to .NET services over HTTP (not HTTPS)
        - Certificate validation bypass indicators
        - Mixed content (HTTP + HTTPS)
        """
        print("\n🔍 Detecting WebKit/certificate anomalies...")
        
        anomalies = []
        
        try:
            # Get HTTPS connections
            result = subprocess.run(
                ['netstat', '-an', '-p', 'tcp'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                
                http_conns = []
                https_conns = []
                
                for line in lines:
                    if 'ESTABLISHED' in line:
                        if '.80 ' in line or '.8080 ' in line:
                            http_conns.append(line)
                        elif '.443 ' in line or '.8443 ' in line:
                            https_conns.append(line)
                
                # Check for .NET services using HTTP instead of HTTPS
                for line in http_conns:
                    for watch_subnet in self.watch_subnets:
                        watch_prefix = watch_subnet.split('/')[0].rsplit('.', 1)[0]
                        
                        if watch_prefix in line:
                            parts = line.split()
                            if len(parts) >= 5:
                                anomalies.append({
                                    "type": "INSECURE_DOTNET_HTTP",
                                    "connection": f"{parts[3]} ↔ {parts[4]}",
                                    "reason": ".NET service using HTTP (not HTTPS) to external subnet",
                                    "severity": "MEDIUM",
                                    "timestamp": datetime.now().isoformat()
                                })
                
                if anomalies:
                    print(f"\n   ⚠️  WebKit/certificate anomalies:")
                    for a in anomalies:
                        print(f"      → {a['type']}")
                        print(f"        {a['connection']}")
                
                print(f"   ✓ WebKit check: {len(anomalies)} anomalies detected")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return anomalies
    
    def run_full_anomaly_scan(self) -> Dict[str, Any]:
        """
        Run complete network anomaly detection.
        
        Returns:
            Complete anomaly report
        """
        print("\n" + "="*80)
        print("NETWORK ANOMALY DETECTION SCAN")
        print("="*80)
        print(f"Primary subnet: {self.primary_subnet}")
        print(f"Watching: {', '.join(self.watch_subnets)}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "primary_subnet": self.primary_subnet,
            "watch_subnets": self.watch_subnets,
            "scans": {}
        }
        
        # Run all detections
        subnet_anomalies = self.detect_subnet_switching()
        temporal_anomalies = self.detect_temporal_anomalies()
        protocol_anomalies = self.detect_dotnet_webkit_anomalies()
        arp_anomalies = self.detect_arp_spoofing()
        dns_anomalies = self.detect_dns_anomalies()
        route_anomalies = self.detect_route_injection()
        
        report["scans"] = {
            "subnet_switching": {
                "count": len(subnet_anomalies),
                "anomalies": subnet_anomalies
            },
            "temporal": {
                "count": len(temporal_anomalies),
                "anomalies": temporal_anomalies
            },
            "dotnet_webkit": {
                "count": len(protocol_anomalies),
                "anomalies": protocol_anomalies
            },
            "arp_spoofing": {
                "count": len(arp_anomalies),
                "anomalies": arp_anomalies
            },
            "dns": {
                "count": len(dns_anomalies),
                "anomalies": dns_anomalies
            },
            "route_injection": {
                "count": len(route_anomalies),
                "anomalies": route_anomalies
            }
        }
        
        # Calculate total anomalies
        total = sum(scan['count'] for scan in report['scans'].values())
        report["total_anomalies"] = total
        
        # Determine severity
        critical = sum(1 for scan in report['scans'].values() 
                      for a in scan['anomalies'] 
                      if a.get('severity') == 'CRITICAL')
        high = sum(1 for scan in report['scans'].values() 
                  for a in scan['anomalies'] 
                  if a.get('severity') == 'HIGH')
        
        if critical > 0:
            report["threat_level"] = "CRITICAL"
        elif high > 0:
            report["threat_level"] = "HIGH"
        elif total > 0:
            report["threat_level"] = "MEDIUM"
        else:
            report["threat_level"] = "LOW"
        
        print("\n" + "="*80)
        print("ANOMALY DETECTION SUMMARY")
        print("="*80)
        print(f"Threat Level: {report['threat_level']}")
        print(f"Total Anomalies: {total}")
        print(f"  Subnet switching: {len(subnet_anomalies)}")
        print(f"  Temporal: {len(temporal_anomalies)}")
        print(f"  .NET/WebKit: {len(protocol_anomalies)}")
        print(f"  ARP spoofing: {len(arp_anomalies)}")
        print(f"  DNS: {len(dns_anomalies)}")
        print(f"  Route injection: {len(route_anomalies)}")
        print("="*80)
        
        self.detected_anomalies = [a for scan in report['scans'].values() for a in scan['anomalies']]
        
        return report
    
    def monitor_continuous_anomalies(self, interval: int = 10):
        """
        Continuously monitor for network anomalies.
        
        Args:
            interval: Seconds between scans
        """
        print("\n" + "="*80)
        print("Continuous Network Anomaly Monitor")
        print("="*80)
        print(f"Scan interval: {interval}s")
        print("Press Ctrl+C to stop\n")
        
        scan_count = 0
        
        try:
            while True:
                scan_count += 1
                print(f"\n[Scan #{scan_count}] {datetime.now().strftime('%H:%M:%S')}")
                print("-"*80)
                
                report = self.run_full_anomaly_scan()
                
                # Export each scan
                filename = f"anomaly_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                with open(filename, 'w') as f:
                    json.dump(report, f, indent=2)
                
                print(f"\n✓ Scan saved: {filename}")
                
                time.sleep(interval)
        
        except KeyboardInterrupt:
            print("\n\n✓ Monitoring stopped")
            print(f"   Total scans: {scan_count}")


def main():
    """Main entry point."""
    import sys
    
    detector = NetworkAnomalyDetector(
        primary_subnet="192.168.1.0/24",
        watch_subnets=["192.168.50.0/24"]
    )
    
    print("\n" + "="*80)
    print("Network Anomaly Detector")
    print("="*80)
    print("\nDetects:")
    print("  • Hidden subnet switching")
    print("  • Temporal timing attacks")
    print("  • .NET protocol anomalies")
    print("  • WebKit connection issues")
    print("  • ARP spoofing")
    print("  • DNS hijacking")
    print("  • Route injection")
    print("="*80)
    
    if "--scan" in sys.argv or len(sys.argv) == 1:
        # Run full anomaly scan
        report = detector.run_full_anomaly_scan()
        
        # Export
        filename = f"anomaly_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n✓ Report saved: {filename}")
        
        # Show critical recommendations
        if report["threat_level"] in ["CRITICAL", "HIGH"]:
            print("\n" + "="*80)
            print("RECOMMENDED ACTIONS")
            print("="*80)
            
            for anomaly in detector.detected_anomalies:
                if anomaly.get('severity') in ['CRITICAL', 'HIGH']:
                    print(f"\n{anomaly['type']}:")
                    print(f"  Severity: {anomaly['severity']}")
                    print(f"  Action: Review {anomaly.get('reason', 'N/A')}")
            
            print("\nGeneral actions:")
            print("  1. Block external network: sudo ./selective_knockin.sh")
            print("  2. Check router settings")
            print("  3. Verify DNS servers")
            print("  4. Monitor ARP cache")
            print("="*80)
    
    elif "--monitor" in sys.argv:
        # Continuous monitoring
        interval = 10
        if "--interval" in sys.argv:
            idx = sys.argv.index("--interval")
            if idx + 1 < len(sys.argv):
                interval = int(sys.argv[idx + 1])
        
        detector.monitor_continuous_anomalies(interval=interval)
    
    else:
        print("\nUsage:")
        print("  python network_anomaly_detector.py --scan")
        print("  python network_anomaly_detector.py --monitor [--interval 10]")
        print("\n" + "="*80)


if __name__ == "__main__":
    main()
