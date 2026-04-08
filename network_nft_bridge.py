"""Network-NFT Bridge - Connect temporal NFT evolution to WiFi/network services."""

import asyncio
import time
import socket
import subprocess
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from blockcode_nft_client import get_blockcode_nft_client


class NetworkNFTBridge:
    """Bridge between network services and blockcode NFT temporal evolution."""
    
    def __init__(self, tesseract_id: str = "network-main"):
        """Initialize network-NFT bridge.
        
        Args:
            tesseract_id: Tesseract network identifier
        """
        self.tesseract_id = tesseract_id
        self.nft_client = get_blockcode_nft_client(
            tesseract_id=tesseract_id,
            local_vertex=[0, 0, 0, 0]
        )
        
        # Network state
        self.wifi_state = {}
        self.network_topology = {}
        self.active_connections = []
        
        # NFT evolution rules
        self.evolution_rules = self._init_evolution_rules()
        
        print(f"✓ Network-NFT Bridge initialized")
        print(f"✓ Tesseract: {tesseract_id}")
    
    def _init_evolution_rules(self) -> Dict[str, Dict[str, Any]]:
        """Initialize rules for network-triggered NFT evolution."""
        return {
            "wifi_connect": {
                "trigger": "WiFi connection established",
                "evolution": "temporal_propagate",
                "t_delta": [0, 0, 0, 1],  # Move forward in time
                "fold": "F1"
            },
            "wifi_disconnect": {
                "trigger": "WiFi disconnection",
                "evolution": "temporal_propagate",
                "t_delta": [0, 0, 0, -1],  # Move backward in time
                "fold": "F2"
            },
            "network_scan": {
                "trigger": "Network scan completed",
                "evolution": "spatial_shift",
                "x_delta": [1, 0, 0, 0],  # Move along X-edge
                "pattern": "AB"
            },
            "peer_discovered": {
                "trigger": "New peer discovered",
                "evolution": "spatial_shift",
                "y_delta": [0, 1, 0, 0],  # Move along Y-edge
                "pattern": "AABB"
            },
            "bandwidth_change": {
                "trigger": "Bandwidth change detected",
                "evolution": "mutate_metadata",
                "metadata_key": "bandwidth_vector"
            },
            "latency_spike": {
                "trigger": "High latency detected",
                "evolution": "temporal_propagate",
                "t_delta": [0, 0, 0, 1],
                "fold": "F3"
            }
        }
    
    def get_wifi_state(self) -> Dict[str, Any]:
        """Get current WiFi connection state."""
        try:
            # macOS: airport command
            result = subprocess.run(
                ['/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport', '-I'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                state = {}
                
                for line in lines:
                    if ':' in line:
                        key, value = line.split(':', 1)
                        state[key.strip()] = value.strip()
                
                return {
                    "connected": len(state) > 0,
                    "ssid": state.get("SSID", ""),
                    "bssid": state.get("BSSID", ""),
                    "channel": state.get("channel", ""),
                    "rssi": state.get("agrCtlRSSI", ""),
                    "noise": state.get("agrCtlNoise", ""),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {"connected": False, "timestamp": datetime.now().isoformat()}
                
        except Exception as e:
            print(f"Error getting WiFi state: {e}")
            return {"connected": False, "error": str(e)}
    
    def get_network_interfaces(self) -> List[Dict[str, Any]]:
        """Get all network interfaces and their status."""
        interfaces = []
        
        try:
            # macOS: ifconfig
            result = subprocess.run(
                ['ifconfig'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                current_interface = {}
                
                for line in result.stdout.split('\n'):
                    if line and not line.startswith('\t'):
                        # New interface
                        if current_interface:
                            interfaces.append(current_interface)
                        
                        interface_name = line.split(':')[0]
                        current_interface = {
                            "name": interface_name,
                            "status": "unknown",
                            "addresses": []
                        }
                    elif 'status:' in line:
                        current_interface["status"] = line.split('status:')[1].strip()
                    elif 'inet ' in line:
                        parts = line.strip().split()
                        if len(parts) >= 2:
                            current_interface["addresses"].append(parts[1])
                
                if current_interface:
                    interfaces.append(current_interface)
        
        except Exception as e:
            print(f"Error getting network interfaces: {e}")
        
        return interfaces
    
    def map_network_to_vertex(self, network_state: Dict[str, Any]) -> List[int]:
        """Map network state to tesseract vertex coordinates.
        
        Maps network properties to 4D space:
        - x: WiFi connected (0=no, 1=yes)
        - y: Ethernet active (0=no, 1=yes)
        - z: VPN active (0=no, 1=yes)
        - t: Time slice (alternates 0/1 based on events)
        """
        x = 1 if network_state.get("wifi_connected", False) else 0
        y = 1 if network_state.get("ethernet_active", False) else 0
        z = 1 if network_state.get("vpn_active", False) else 0
        t = network_state.get("time_slice", 0)
        
        return [x, y, z, t]
    
    def evolve_nft_on_wifi_change(self, 
                                   pattern_code: str,
                                   wifi_event: str) -> Optional[Dict[str, Any]]:
        """Evolve NFT when WiFi state changes.
        
        Args:
            pattern_code: NFT pattern code
            wifi_event: Event type ('connect' or 'disconnect')
            
        Returns:
            Evolved NFT record or None
        """
        # Get current NFT
        nft = self.nft_client.get_nft_by_pattern(pattern_code)
        if not nft:
            print(f"NFT not found: {pattern_code}")
            return None
        
        current_vertex = nft["vertex"]
        
        # Determine evolution based on WiFi event
        if wifi_event == "connect":
            # WiFi connects → move forward in time (t: 0→1)
            new_t = 1 if current_vertex[3] == 0 else 0  # Toggle
            target_vertex = [current_vertex[0], current_vertex[1], current_vertex[2], new_t]
            fold = "F1"
        elif wifi_event == "disconnect":
            # WiFi disconnects → move backward in time (t: 1→0)
            new_t = 0 if current_vertex[3] == 1 else 1  # Toggle
            target_vertex = [current_vertex[0], current_vertex[1], current_vertex[2], new_t]
            fold = "F2"
        else:
            print(f"Unknown WiFi event: {wifi_event}")
            return None
        
        # Verify it's a T-edge traversal
        edge_type = self.nft_client._get_edge_type(current_vertex, target_vertex)
        if edge_type != "T-edge":
            print(f"Not a T-edge: {edge_type}")
            return None
        
        # Propagate temporally
        print(f"\n🌐 WiFi {wifi_event} detected")
        print(f"   Evolving NFT: {pattern_code}")
        print(f"   {current_vertex} → {target_vertex}")
        
        evolved = self.nft_client.propagate_temporal(
            pattern_code=pattern_code,
            from_vertex=current_vertex,
            to_vertex=target_vertex,
            fold_operation=fold
        )
        
        # Add network metadata
        wifi_state = self.get_wifi_state()
        evolved["metadata"]["network_event"] = wifi_event
        evolved["metadata"]["wifi_state"] = wifi_state
        
        return evolved
    
    def evolve_nft_on_network_scan(self,
                                   pattern_code: str,
                                   scan_results: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Evolve NFT when network scan completes.
        
        Args:
            pattern_code: NFT pattern code
            scan_results: Network scan results
            
        Returns:
            Transfer record or None
        """
        nft = self.nft_client.get_nft_by_pattern(pattern_code)
        if not nft:
            return None
        
        current_vertex = nft["vertex"]
        
        # Network scan → move along X-edge (spatial shift)
        new_x = 1 if current_vertex[0] == 0 else 0  # Toggle X
        target_vertex = [new_x, current_vertex[1], current_vertex[2], current_vertex[3]]
        
        print(f"\n📡 Network scan completed")
        print(f"   Shifting NFT: {pattern_code}")
        print(f"   {current_vertex} → {target_vertex}")
        
        # Transfer NFT
        transfer = self.nft_client.transfer_nft(
            pattern_code=pattern_code,
            from_vertex=current_vertex,
            to_vertex=target_vertex,
            new_owner_pattern=nft["owner_pattern"]  # Keep same owner
        )
        
        # Add scan results to metadata
        nft["metadata"]["scan_results"] = scan_results
        nft["metadata"]["scan_timestamp"] = datetime.now().isoformat()
        
        return transfer
    
    def create_network_nft(self, network_state: Dict[str, Any]) -> Dict[str, Any]:
        """Create an NFT representing current network state.
        
        Args:
            network_state: Current network state dictionary
            
        Returns:
            Created NFT record
        """
        # Map network state to vertex
        vertex = self.map_network_to_vertex(network_state)
        
        # Generate pattern code based on network
        wifi = "AB" if network_state.get("wifi_connected") else "AABB"
        rhythm = "3:3" if network_state.get("ethernet_active") else "2:4"
        structure = "P&B"
        transform = "F1"
        pattern_code = f"{wifi}.{rhythm}.{structure}.{transform}"
        
        # Create metadata
        metadata = {
            "type": "network_state_nft",
            "network_state": network_state,
            "wifi_state": self.get_wifi_state(),
            "interfaces": self.get_network_interfaces(),
            "created_at": datetime.now().isoformat()
        }
        
        # Mint NFT
        nft = self.nft_client.mint_nft(
            pattern_code=pattern_code,
            vertex=vertex,
            owner_pattern="NETWORK.SYS.BRIDGE.F0",
            metadata=metadata
        )
        
        print(f"\n🎨 Network NFT minted")
        print(f"   Pattern: {pattern_code}")
        print(f"   Vertex: {vertex}")
        
        return nft
    
    async def monitor_network_and_evolve(self, 
                                        nft_patterns: List[str],
                                        interval: int = 10):
        """Monitor network and evolve NFTs based on changes.
        
        Args:
            nft_patterns: List of NFT patterns to monitor
            interval: Polling interval in seconds
        """
        print(f"\n🔍 Starting network monitor...")
        print(f"   Monitoring {len(nft_patterns)} NFTs")
        print(f"   Poll interval: {interval}s")
        print(f"   Press Ctrl+C to stop\n")
        
        previous_wifi = self.get_wifi_state()
        
        try:
            while True:
                await asyncio.sleep(interval)
                
                # Check WiFi state
                current_wifi = self.get_wifi_state()
                
                # Detect WiFi change
                wifi_changed = previous_wifi.get("connected") != current_wifi.get("connected")
                
                if wifi_changed:
                    event = "connect" if current_wifi.get("connected") else "disconnect"
                    
                    # Evolve all monitored NFTs
                    for pattern in nft_patterns:
                        self.evolve_nft_on_wifi_change(pattern, event)
                    
                    previous_wifi = current_wifi
                
                # Check network interfaces
                interfaces = self.get_network_interfaces()
                active_count = sum(1 for i in interfaces if i.get("status") == "active")
                
                print(f"[{datetime.now().strftime('%H:%M:%S')}] "
                      f"WiFi: {current_wifi.get('connected')}, "
                      f"Active interfaces: {active_count}")
        
        except KeyboardInterrupt:
            print("\n\n✓ Network monitor stopped")
    
    def get_network_topology_as_tesseract(self) -> Dict[str, Any]:
        """Map current network topology to tesseract structure.
        
        Returns:
            Network topology mapped to tesseract vertices
        """
        wifi_state = self.get_wifi_state()
        interfaces = self.get_network_interfaces()
        
        # Map network devices to tesseract vertices
        topology = {
            "vertices": [],
            "edges": [],
            "timestamp": datetime.now().isoformat()
        }
        
        # Local device = origin vertex
        topology["vertices"].append({
            "vertex": [0, 0, 0, 0],
            "device": "localhost",
            "interfaces": [i["name"] for i in interfaces if i.get("status") == "active"]
        })
        
        # WiFi AP = vertex along X-edge if connected
        if wifi_state.get("connected"):
            topology["vertices"].append({
                "vertex": [1, 0, 0, 0],
                "device": "wifi_ap",
                "ssid": wifi_state.get("ssid"),
                "bssid": wifi_state.get("bssid")
            })
            
            topology["edges"].append({
                "from": [0, 0, 0, 0],
                "to": [1, 0, 0, 0],
                "type": "X-edge",
                "protocol": "WiFi",
                "transform": "AB"
            })
        
        return topology


def create_network_nft_bridge(tesseract_id: str = "network-main") -> NetworkNFTBridge:
    """Create a network-NFT bridge instance.
    
    Args:
        tesseract_id: Tesseract network identifier
        
    Returns:
        Configured NetworkNFTBridge instance
    """
    return NetworkNFTBridge(tesseract_id)


if __name__ == "__main__":
    # Example usage
    bridge = create_network_nft_bridge()
    
    # Get current network state
    wifi = bridge.get_wifi_state()
    print(f"\nWiFi State: {wifi}")
    
    interfaces = bridge.get_network_interfaces()
    print(f"\nNetwork Interfaces: {len(interfaces)}")
    for iface in interfaces:
        print(f"  {iface['name']}: {iface.get('status', 'unknown')}")
    
    # Get network topology as tesseract
    topology = bridge.get_network_topology_as_tesseract()
    print(f"\nNetwork Topology (Tesseract):")
    print(f"  Vertices: {len(topology['vertices'])}")
    print(f"  Edges: {len(topology['edges'])}")
