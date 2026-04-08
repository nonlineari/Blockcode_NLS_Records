"""Demo: NFT temporal evolution triggered by network events."""

import sys
import asyncio
sys.path.insert(0, '..')

from network_nft_bridge import create_network_nft_bridge
from blockcode_nft_client import get_blockcode_nft_client


async def main():
    """Demonstrate network-triggered NFT evolution."""
    
    print("="*70)
    print("Network-Triggered NFT Temporal Evolution Demo")
    print("="*70 + "\n")
    
    # Initialize bridge
    bridge = create_network_nft_bridge("network-demo")
    client = bridge.nft_client
    
    # Step 1: Create initial NFT
    print("Step 1: Creating initial music NFT...")
    print("-"*70)
    
    nft = client.mint_nft(
        pattern_code="AB.2:4.P&B.F1",
        vertex=[0, 0, 0, 0],  # t=0 (present)
        owner_pattern="NNLR.NETWORK.F0",
        metadata={
            "title": "Network Rave Track 001",
            "artist": "NNLR",
            "bpm": 140,
            "audio_vector": [0.7, 0.2, 0.9, 1.0],
            "created_via": "network_bridge"
        }
    )
    
    print(f"✓ NFT created: {nft['pattern_code']}")
    print(f"  Vertex: {nft['vertex']}")
    print(f"  Owner: {nft['owner_pattern']}")
    
    # Step 2: Get current network state
    print("\n\nStep 2: Checking network state...")
    print("-"*70)
    
    wifi_state = bridge.get_wifi_state()
    interfaces = bridge.get_network_interfaces()
    
    print(f"WiFi Connected: {wifi_state.get('connected', False)}")
    if wifi_state.get('connected'):
        print(f"  SSID: {wifi_state.get('ssid', 'N/A')}")
        print(f"  Signal: {wifi_state.get('rssi', 'N/A')} dBm")
    
    print(f"\nActive Interfaces: {sum(1 for i in interfaces if i.get('status') == 'active')}")
    
    # Step 3: Create network topology NFT
    print("\n\nStep 3: Creating network topology NFT...")
    print("-"*70)
    
    network_state = {
        "wifi_connected": wifi_state.get('connected', False),
        "ethernet_active": any(i.get('name', '').startswith('en') and i.get('status') == 'active' for i in interfaces),
        "vpn_active": False,
        "time_slice": 0
    }
    
    topology_nft = bridge.create_network_nft(network_state)
    print(f"✓ Network NFT created: {topology_nft['pattern_code']}")
    print(f"  Represents: {network_state}")
    
    # Step 4: Simulate WiFi connection change
    print("\n\nStep 4: Simulating WiFi events...")
    print("-"*70)
    
    if wifi_state.get('connected'):
        print("Current state: WiFi connected")
        print("Simulating: WiFi disconnect event")
        event = "disconnect"
    else:
        print("Current state: WiFi disconnected")
        print("Simulating: WiFi connect event")
        event = "connect"
    
    # Evolve NFT based on WiFi event
    evolved = bridge.evolve_nft_on_wifi_change("AB.2:4.P&B.F1", event)
    
    if evolved:
        print(f"\n✓ NFT evolved!")
        print(f"  New pattern: {evolved['pattern_code']}")
        print(f"  New vertex: {evolved['vertex']}")
        print(f"  Evolution: T-edge traversal (temporal propagation)")
        print(f"  Trigger: WiFi {event}")
    
    # Step 5: Map network topology to tesseract
    print("\n\nStep 5: Mapping network to tesseract...")
    print("-"*70)
    
    topology = bridge.get_network_topology_as_tesseract()
    print(f"Tesseract Vertices: {len(topology['vertices'])}")
    for v in topology['vertices']:
        print(f"  {v['vertex']}: {v['device']}")
    
    print(f"\nTesseract Edges: {len(topology['edges'])}")
    for e in topology['edges']:
        print(f"  {e['from']} → {e['to']}: {e['type']} ({e['protocol']})")
    
    # Step 6: Show all NFTs
    print("\n\nStep 6: All NFTs in tesseract...")
    print("-"*70)
    
    all_nfts = client.list_all_nfts()
    for nft in all_nfts:
        print(f"\n{nft['pattern_code']}:")
        print(f"  Vertex: {nft['vertex']}")
        print(f"  Owner: {nft['owner_pattern']}")
        print(f"  Created: {nft['created_at']}")
        if nft['transfer_history']:
            print(f"  Transfers: {len(nft['transfer_history'])}")
    
    # Step 7: Offer continuous monitoring
    print("\n\n" + "="*70)
    print("Network Monitoring Available")
    print("="*70)
    print("\nTo start continuous network monitoring and automatic NFT evolution:")
    print("  python network_evolution_demo.py --monitor")
    print("\nThis will:")
    print("  • Monitor WiFi connect/disconnect events")
    print("  • Monitor network interface changes")
    print("  • Automatically evolve NFTs through T-edges")
    print("  • Map network topology to tesseract structure")
    
    # Check if --monitor flag
    if '--monitor' in sys.argv:
        print("\n\nStarting continuous monitor...")
        print("Press Ctrl+C to stop\n")
        
        nft_patterns = [nft['pattern_code'] for nft in all_nfts]
        await bridge.monitor_network_and_evolve(nft_patterns, interval=5)
    
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
