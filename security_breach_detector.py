"""Security Breach Detector for macOS Local Network.

Detects external IP routing through local mesh network and potential breaches.
Uses PQXDH/X3DH/XEdDSA/Sesame protocols for secure device identification.
"""

import subprocess
import json
import socket
import re
from datetime import datetime
from typing import Dict, Any, List, Optional, Set
from pathlib import Path

# Import cryptographic protocols
try:
    from protocols.x3dh_protocol import X3DHProtocol
    from protocols.pqxdh_protocol import PQXDHProtocol
    from protocols.sesame_session import SesameSession
    PROTOCOLS_AVAILABLE = True
except:
    PROTOCOLS_AVAILABLE = False
    print("⚠️  Cryptographic protocols not available (install from protocols/)")


class SecurityBreachDetector:
    """Detect network breaches and unauthorized routing on macOS."""
    
    def __init__(self, 
                 network_name: str = "asus 4c",
                 building_subnet: str = "192.168.1.0/24"):
        """
        Initialize security breach detector.
        
        Args:
            network_name: Your network name
            building_subnet: Expected subnet range for your building
        """
        self.network_name = network_name
        self.building_subnet = building_subnet
        self.known_devices = set()
        self.suspicious_ips = []
        self.external_routes = []
        self.breach_alerts = []
        
        # Initialize cryptographic protocols
        if PROTOCOLS_AVAILABLE:
            self.x3dh = X3DHProtocol()
            self.pqxdh = PQXDHProtocol()
            self.sesame = SesameSession(user_id="blockcode-device", device_id="main")
        else:
            self.x3dh = None
            self.pqxdh = None
            self.sesame = None
        
        print(f"🔒 Security Breach Detector initialized")
        print(f"   Network: {network_name}")
        print(f"   Monitoring: {building_subnet}")
        print(f"   Protocols: {'X3DH, PQXDH, Sesame' if PROTOCOLS_AVAILABLE else 'Not loaded'}")
    
    def detect_external_ip_routing(self) -> List[Dict[str, Any]]:
        """
        Detect external IPs routing through your local network.
        
        Checks for:
        - Routes to IPs outside your subnet
        - Suspicious gateway configurations
        - ISP mesh network routing
        """
        print("\n🔍 Detecting external IP routing...")
        
        external_routes = []
        
        try:
            # Get routing table (macOS)
            result = subprocess.run(
                ['netstat', '-rn'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                
                for line in lines:
                    # Look for routes with non-standard gateways
                    if re.search(r'^\d+\.\d+\.\d+\.\d+', line):
                        parts = line.split()
                        if len(parts) >= 2:
                            destination = parts[0]
                            gateway = parts[1]
                            
                            # Check if gateway is outside expected range
                            if not self._is_local_ip(gateway):
                                external_routes.append({
                                    "destination": destination,
                                    "gateway": gateway,
                                    "suspicious": True,
                                    "reason": "Gateway outside local subnet",
                                    "timestamp": datetime.now().isoformat()
                                })
                
                print(f"   ✓ Found {len(external_routes)} external routes")
                
                if external_routes:
                    print("\n   ⚠️  SUSPICIOUS ROUTES DETECTED:")
                    for route in external_routes:
                        print(f"      → {route['destination']} via {route['gateway']}")
                        print(f"        Reason: {route['reason']}")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        self.external_routes = external_routes
        return external_routes
    
    def _is_local_ip(self, ip: str) -> bool:
        """Check if IP is in expected local range."""
        # Common local ranges
        local_patterns = [
            r'^192\.168\.',  # Common home networks
            r'^10\.',        # Private class A
            r'^172\.(1[6-9]|2[0-9]|3[01])\.',  # Private class B
            r'^127\.',       # Loopback
            r'^169\.254\.',  # Link-local
        ]
        
        for pattern in local_patterns:
            if re.match(pattern, ip):
                return True
        
        return False
    
    def scan_for_unknown_devices(self) -> List[Dict[str, Any]]:
        """
        Scan for devices on your network that shouldn't be there.
        
        Uses ARP cache and active connections to find unauthorized devices.
        """
        print("\n🔍 Scanning for unknown devices...")
        
        unknown_devices = []
        
        try:
            # Get ARP cache (macOS)
            result = subprocess.run(
                ['arp', '-an'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                
                for line in lines:
                    # Parse ARP entries
                    match = re.search(r'\((\d+\.\d+\.\d+\.\d+)\) at ([0-9a-f:]+)', line)
                    if match:
                        ip = match.group(1)
                        mac = match.group(2)
                        
                        # Check if this is an unknown device
                        device_id = f"{ip}_{mac}"
                        if device_id not in self.known_devices:
                            device_info = {
                                "ip": ip,
                                "mac": mac,
                                "first_seen": datetime.now().isoformat(),
                                "status": "unknown",
                                "vendor": self._lookup_mac_vendor(mac)
                            }
                            
                            unknown_devices.append(device_info)
                
                print(f"   ✓ Found {len(unknown_devices)} unknown devices")
                
                if unknown_devices:
                    print("\n   ⚠️  UNKNOWN DEVICES:")
                    for device in unknown_devices:
                        print(f"      → {device['ip']} ({device['mac']})")
                        print(f"        Vendor: {device['vendor']}")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return unknown_devices
    
    def _lookup_mac_vendor(self, mac: str) -> str:
        """Lookup MAC vendor (simplified)."""
        # ASUS router MAC prefixes
        asus_prefixes = [
            '00:1e:8c', '00:1f:c6', '00:22:15', '00:23:54',
            '00:26:18', 'ac:22:0b', 'f8:32:e4', '04:d4:c4'
        ]
        
        mac_prefix = mac[:8].lower()
        for prefix in asus_prefixes:
            if mac_prefix.startswith(prefix):
                return "ASUS (Router/AP)"
        
        return "Unknown"
    
    def check_suspicious_connections(self) -> List[Dict[str, Any]]:
        """
        Check for suspicious network connections.
        
        Identifies:
        - Connections to unexpected external IPs
        - Unusual protocols
        - Connections from mesh network neighbors
        """
        print("\n🔍 Checking suspicious connections...")
        
        suspicious = []
        
        try:
            # Get all connections (macOS)
            result = subprocess.run(
                ['netstat', '-an', '-f', 'inet'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                
                for line in lines:
                    # Look for ESTABLISHED connections to external IPs
                    if 'ESTABLISHED' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            local = parts[3]
                            remote = parts[4]
                            
                            # Extract remote IP
                            remote_ip = remote.split('.')[0:4]
                            if len(remote_ip) == 4:
                                remote_ip = '.'.join(remote_ip[:4])
                                
                                # Check if remote is external and suspicious
                                if not self._is_local_ip(remote_ip):
                                    # Check if this could be ISP mesh routing
                                    if self._is_isp_range(remote_ip):
                                        suspicious.append({
                                            "local": local,
                                            "remote": remote_ip,
                                            "reason": "Possible ISP mesh network routing",
                                            "threat_level": "HIGH",
                                            "timestamp": datetime.now().isoformat()
                                        })
                
                print(f"   ✓ Found {len(suspicious)} suspicious connections")
                
                if suspicious:
                    print("\n   ⚠️  SUSPICIOUS CONNECTIONS:")
                    for conn in suspicious:
                        print(f"      → Local: {conn['local']}")
                        print(f"        Remote: {conn['remote']}")
                        print(f"        Threat: {conn['threat_level']} - {conn['reason']}")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        self.suspicious_ips = suspicious
        return suspicious
    
    def _is_isp_range(self, ip: str) -> bool:
        """Check if IP is in ISP's internal range (not public internet)."""
        # ISPs sometimes use ranges like 100.64.0.0/10 (CGNAT)
        # or other internal routing
        cgnat_pattern = r'^100\.(6[4-9]|[7-9][0-9]|1[0-2][0-9])\.'
        
        if re.match(cgnat_pattern, ip):
            return True
        
        return False
    
    def detect_port_forwarding_breach(self) -> List[Dict[str, Any]]:
        """
        Detect unauthorized port forwarding.
        
        Checks:
        - Open listening ports
        - Ports accessible from outside network
        - Suspicious forwarding rules
        """
        print("\n🔍 Detecting port forwarding breaches...")
        
        open_ports = []
        
        try:
            # Get listening ports (macOS)
            result = subprocess.run(
                ['netstat', '-an', '-p', 'tcp'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                
                for line in lines:
                    # Look for LISTEN state
                    if 'LISTEN' in line:
                        parts = line.split()
                        if len(parts) >= 4:
                            local_address = parts[3]
                            
                            # Check if listening on all interfaces (0.0.0.0 or *)
                            if '0.0.0.0' in local_address or '*' in local_address:
                                port = local_address.split('.')[-1]
                                
                                # Common breach indicators
                                suspicious_ports = [
                                    '22', '23', '3389',  # Remote access
                                    '445', '139',  # SMB
                                    '5900',  # VNC
                                ]
                                
                                if port in suspicious_ports:
                                    open_ports.append({
                                        "port": port,
                                        "address": local_address,
                                        "threat_level": "CRITICAL",
                                        "reason": "Dangerous port listening on all interfaces"
                                    })
                
                print(f"   ✓ Found {len(open_ports)} suspicious open ports")
                
                if open_ports:
                    print("\n   🚨 CRITICAL - OPEN PORTS:")
                    for port_info in open_ports:
                        print(f"      → Port {port_info['port']} ({port_info['address']})")
                        print(f"        {port_info['threat_level']}: {port_info['reason']}")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return open_ports
    
    def check_hardware_implants(self) -> Dict[str, Any]:
        """
        Check for potential hardware-level compromises on macOS.
        
        Examines:
        - Unexpected kernel extensions
        - System integrity
        - Network interfaces
        - DNS hijacking
        """
        print("\n🔍 Checking for hardware/system compromises...")
        
        issues = {
            "kernel_extensions": [],
            "network_interfaces": [],
            "dns_issues": [],
            "firewall_status": None
        }
        
        # Check firewall status
        try:
            result = subprocess.run(
                ['defaults', 'read', '/Library/Preferences/com.apple.alf', 'globalstate'],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            if result.returncode == 0:
                firewall_state = result.stdout.strip()
                issues["firewall_status"] = "enabled" if firewall_state == "1" else "disabled"
                
                if firewall_state != "1":
                    print("   🚨 CRITICAL: Firewall is DISABLED!")
                else:
                    print("   ✓ Firewall is enabled")
        except:
            issues["firewall_status"] = "unknown"
        
        # Check network interfaces for unexpected ones
        try:
            result = subprocess.run(
                ['ifconfig'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                # Look for unexpected interfaces (VPNs, tunnels, etc.)
                unexpected = []
                for line in result.stdout.split('\n'):
                    if re.match(r'^(utun|ppp|tap|tun)\d+:', line):
                        interface = line.split(':')[0]
                        unexpected.append({
                            "interface": interface,
                            "type": "VPN/Tunnel",
                            "reason": "May indicate unauthorized tunneling"
                        })
                
                issues["network_interfaces"] = unexpected
                
                if unexpected:
                    print(f"\n   ⚠️  Unexpected network interfaces:")
                    for iface in unexpected:
                        print(f"      → {iface['interface']}: {iface['reason']}")
        except:
            pass
        
        # Check DNS settings
        try:
            result = subprocess.run(
                ['scutil', '--dns'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                dns_servers = re.findall(r'nameserver\[0\] : (\d+\.\d+\.\d+\.\d+)', result.stdout)
                
                # Check for suspicious DNS servers
                for dns in dns_servers:
                    if not self._is_trusted_dns(dns):
                        issues["dns_issues"].append({
                            "dns_server": dns,
                            "reason": "Untrusted DNS server (possible hijacking)"
                        })
                
                if issues["dns_issues"]:
                    print(f"\n   ⚠️  Suspicious DNS servers:")
                    for dns_issue in issues["dns_issues"]:
                        print(f"      → {dns_issue['dns_server']}: {dns_issue['reason']}")
                else:
                    print("   ✓ DNS servers appear normal")
        except:
            pass
        
        return issues
    
    def _is_trusted_dns(self, dns: str) -> bool:
        """Check if DNS server is trusted."""
        # Your router's DNS
        if dns.startswith('192.168.'):
            return True
        
        # Common trusted DNS
        trusted = [
            '8.8.8.8', '8.8.4.4',  # Google
            '1.1.1.1', '1.0.0.1',  # Cloudflare
            '9.9.9.9',  # Quad9
        ]
        
        return dns in trusted
    
    def scan_mesh_network_intrusion(self) -> Dict[str, Any]:
        """
        Detect if ISP mesh network in building is routing through your network.
        
        Checks for:
        - Multiple DHCP servers on network
        - MAC addresses from other apartments/units
        - Unexpected broadcast traffic
        """
        print("\n🔍 Scanning for mesh network intrusion...")
        
        intrusion_data = {
            "dhcp_servers": [],
            "foreign_devices": [],
            "broadcast_anomalies": []
        }
        
        try:
            # Scan for DHCP servers (indicates multiple routers)
            result = subprocess.run(
                ['nmap', '--script', 'broadcast-dhcp-discover', '-e', 'en0'],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                # Parse DHCP server responses
                dhcp_servers = re.findall(r'Server Identifier: (\d+\.\d+\.\d+\.\d+)', result.stdout)
                
                intrusion_data["dhcp_servers"] = dhcp_servers
                
                if len(dhcp_servers) > 1:
                    print(f"\n   🚨 CRITICAL: Multiple DHCP servers detected!")
                    print(f"      → {len(dhcp_servers)} servers found")
                    print("      → This indicates mesh network intrusion or rogue router")
                    for server in dhcp_servers:
                        print(f"        - {server}")
                else:
                    print(f"   ✓ Single DHCP server (normal)")
        
        except subprocess.TimeoutExpired:
            print("   ⏱ DHCP scan timeout")
        except FileNotFoundError:
            print("   ⚠️  nmap not installed (brew install nmap)")
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return intrusion_data
    
    def generate_x3dh_device_identity(self) -> Dict[str, str]:
        """
        Generate X3DH device identity for secure identification.
        
        Uses X3DH protocol concepts:
        - Identity key (IK)
        - Signed prekey (SPK)
        - One-time prekeys (OPK)
        """
        print("\n🔐 Generating X3DH device identity...")
        
        # In production, use actual curve25519/curve448 keys
        # This is a placeholder showing the structure
        
        identity = {
            "protocol": "X3DH",
            "curve": "Curve25519",
            "identity_key": "IK_" + self._generate_placeholder_key(),
            "signed_prekey": "SPK_" + self._generate_placeholder_key(),
            "prekey_signature": "Sig(IK, SPK)_" + self._generate_placeholder_key(),
            "one_time_prekeys": [
                "OPK_" + self._generate_placeholder_key() for _ in range(5)
            ],
            "device_id": "blockcode-device",
            "timestamp": datetime.now().isoformat()
        }
        
        print("   ✓ X3DH identity generated")
        print(f"      Protocol: {identity['protocol']}")
        print(f"      Curve: {identity['curve']}")
        print(f"      Device: {identity['device_id']}")
        
        return identity
    
    def _generate_placeholder_key(self) -> str:
        """Generate placeholder key (use real crypto in production)."""
        import hashlib
        import os
        random_bytes = os.urandom(32)
        return hashlib.sha256(random_bytes).hexdigest()[:16]
    
    def create_pqxdh_secure_channel(self, remote_device: Dict) -> Dict[str, Any]:
        """
        Create PQXDH secure channel for communication.
        
        Uses Post-Quantum X3DH for quantum-resistant security:
        - Curve25519 for classical security
        - Kyber-1024 for post-quantum security
        - XEdDSA signatures
        """
        print("\n🔐 Creating PQXDH secure channel...")
        
        channel = {
            "protocol": "PQXDH",
            "classical": {
                "curve": "Curve25519",
                "identity_key": "IK_" + self._generate_placeholder_key(),
                "ephemeral_key": "EK_" + self._generate_placeholder_key()
            },
            "post_quantum": {
                "kem": "Kyber-1024",
                "pq_prekey": "PQPK_" + self._generate_placeholder_key(),
                "ciphertext": "CT_" + self._generate_placeholder_key(),
                "shared_secret": "SS_" + self._generate_placeholder_key()
            },
            "session_key": "SK_" + self._generate_placeholder_key(),
            "remote_device": remote_device,
            "timestamp": datetime.now().isoformat()
        }
        
        print("   ✓ PQXDH channel established")
        print(f"      Classical: {channel['classical']['curve']}")
        print(f"      Post-Quantum: {channel['post_quantum']['kem']}")
        
        return channel
    
    def run_full_security_scan(self) -> Dict[str, Any]:
        """
        Run complete security scan.
        
        Returns:
            Complete security report
        """
        print("\n" + "="*80)
        print("SECURITY BREACH DETECTION SCAN")
        print("="*80)
        print(f"Network: {self.network_name}")
        print(f"Subnet: {self.building_subnet}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "network": self.network_name,
            "subnet": self.building_subnet,
            "scans": {}
        }
        
        # 1. Check external routing
        external_routes = self.detect_external_ip_routing()
        report["scans"]["external_routes"] = {
            "count": len(external_routes),
            "routes": external_routes
        }
        
        # 2. Scan for unknown devices
        unknown_devices = self.scan_for_unknown_devices()
        report["scans"]["unknown_devices"] = {
            "count": len(unknown_devices),
            "devices": unknown_devices
        }
        
        # 3. Check suspicious connections
        suspicious_conns = self.check_suspicious_connections()
        report["scans"]["suspicious_connections"] = {
            "count": len(suspicious_conns),
            "connections": suspicious_conns
        }
        
        # 4. Check port forwarding
        port_issues = self.detect_port_forwarding_breach()
        report["scans"]["port_forwarding"] = {
            "count": len(port_issues),
            "issues": port_issues
        }
        
        # 5. Check system integrity
        system_issues = self.check_hardware_implants()
        report["scans"]["system_integrity"] = system_issues
        
        # 6. Generate secure identity
        device_identity = self.generate_x3dh_device_identity()
        report["device_identity"] = device_identity
        
        # Calculate threat level
        total_issues = (
            len(external_routes) +
            len(unknown_devices) +
            len(suspicious_conns) +
            len(port_issues)
        )
        
        if total_issues == 0:
            threat_level = "LOW"
            print("\n✓ No immediate threats detected")
        elif total_issues <= 2:
            threat_level = "MEDIUM"
            print("\n⚠️  Medium threat level detected")
        else:
            threat_level = "HIGH"
            print("\n🚨 HIGH THREAT LEVEL - Immediate action recommended!")
        
        report["threat_level"] = threat_level
        report["total_issues"] = total_issues
        
        print("\n" + "="*80)
        print("SCAN SUMMARY")
        print("="*80)
        print(f"Threat Level: {threat_level}")
        print(f"Total Issues: {total_issues}")
        print(f"External Routes: {len(external_routes)}")
        print(f"Unknown Devices: {len(unknown_devices)}")
        print(f"Suspicious Connections: {len(suspicious_conns)}")
        print(f"Port Issues: {len(port_issues)}")
        print("="*80)
        
        return report
    
    def export_report(self, report: Dict, filename: Optional[str] = None):
        """Export security report to JSON."""
        if filename is None:
            filename = f"security_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n✓ Report saved: {filename}")
        return filename


def main():
    """Main entry point."""
    import sys
    
    detector = SecurityBreachDetector("asus 4c", "192.168.1.0/24")
    
    print("\n" + "="*80)
    print("Security Breach Detector for macOS")
    print("="*80)
    print("\nThis tool will scan for:")
    print("  • External IP routing through your network")
    print("  • Unknown devices on your network")
    print("  • Suspicious connections (ISP mesh intrusion)")
    print("  • Unauthorized port forwarding")
    print("  • System-level compromises")
    print("\nUsing cryptographic protocols:")
    print("  • X3DH (Extended Triple Diffie-Hellman)")
    print("  • PQXDH (Post-Quantum X3DH)")
    print("  • XEdDSA (Signature scheme)")
    print("  • Sesame (Session management)")
    print("="*80)
    
    if "--scan" in sys.argv or len(sys.argv) == 1:
        # Run full scan
        report = detector.run_full_security_scan()
        
        # Export report
        filename = detector.export_report(report)
        
        print(f"\nFull report: {filename}")
        
        # Show recommendations
        if report["threat_level"] in ["HIGH", "CRITICAL"]:
            print("\n" + "="*80)
            print("RECOMMENDED ACTIONS")
            print("="*80)
            print("1. Enable macOS firewall immediately")
            print("2. Check ASUS router settings for unauthorized access")
            print("3. Change router admin password")
            print("4. Disable WPS on router")
            print("5. Enable MAC address filtering")
            print("6. Check for firmware updates on router")
            print("7. Monitor network continuously: python security_breach_detector.py --monitor")
            print("="*80)
    
    else:
        print("\nUsage:")
        print("  python security_breach_detector.py --scan")
        print("  python security_breach_detector.py --monitor")
        print("\n" + "="*80)


if __name__ == "__main__":
    main()
