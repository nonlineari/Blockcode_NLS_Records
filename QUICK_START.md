# Quick Start Guide - Blockcode NFT System

Get started with the blockcode NFT system in 5 minutes.

---

## Option 1: Try the Simulators (Fastest)

### CLI Simulator Demo
```bash
cd ~/blockcode
python blockcode_simulator.py --demo
```

Press Enter at each step to see:
- NFT minting at tesseract vertices
- Temporal evolution through T-edges
- Spatial movement through X/Y-edges
- Real-time statistics

### Web Simulator
```bash
cd ~/blockcode
open web_simulator.html
```

Click buttons to:
- Mint NFTs
- Trigger WiFi events
- Watch tesseract visualization
- See live statistics

---

## Option 2: Run Basic Examples

### Mint Your First NFT
```bash
cd ~/blockcode
python examples/mint_blockcode_nft.py
```

Output:
```
══════════════════════════════════════════════════════════════
Minting NNLR Music NFT with Blockcode
══════════════════════════════════════════════════════════════

✓ NFT minted: AB.2:4.P&B.F1
  Vertex: [0, 0, 0, 0]
  Owner: AABB.3:3.P|B.F2
```

### Transfer an NFT
```bash
python examples/transfer_nft.py
```

See NFT move across tesseract vertices.

### Network Evolution
```bash
python examples/network_evolution_demo.py
```

Watch NFTs evolve when network state changes.

---

## Option 3: Interactive Python

```python
from blockcode_nft_client import get_blockcode_nft_client

# Create client
client = get_blockcode_nft_client()

# Mint NFT
nft = client.mint_nft(
    pattern_code="AB.2:4.P&B.F1",
    vertex=[0, 0, 0, 0],
    owner_pattern="MYPATTERN.F0",
    metadata={"title": "My First NFT"}
)

print(f"Minted: {nft['pattern_code']}")

# Transfer NFT
transfer = client.transfer_nft(
    pattern_code="AB.2:4.P&B.F1",
    from_vertex=[0, 0, 0, 0],
    to_vertex=[1, 0, 0, 0],
    new_owner_pattern="MYPATTERN.F0"
)

print(f"Transferred via {transfer['path']}")

# View all NFTs
all_nfts = client.list_all_nfts()
print(f"Total NFTs: {len(all_nfts)}")
```

---

## Understanding the System

### What is Blockcode NFT?

Instead of:
```
Traditional NFT:
  Address: 0x7f3d9a2b...
  Token ID: 12345
  Cost: $2 gas fee
```

You get:
```
Blockcode NFT:
  Pattern: AB.2:4.P&B.F1
  Vertex: [0, 0, 0, 0] (4D position)
  Cost: Free (path distance)
```

### What is the Tesseract?

A 4D hypercube with:
- **16 vertices**: NFT locations
- **32 edges**: Transfer paths
- **4 dimensions**: x, y, z, t (space + time)

```
Example:
  [0, 0, 0, 0] = Origin, present time
  [1, 0, 0, 0] = One step along X-axis
  [0, 0, 0, 1] = Same place, future time
```

### What are the Edge Types?

- **X-edge**: Spatial movement (left/right)
- **Y-edge**: Spatial movement (up/down)
- **Z-edge**: Spatial movement (forward/back)
- **T-edge**: Temporal movement (past/future)

---

## Key Concepts in 30 Seconds

1. **Pattern Codes**: `AB.2:4.P&B.F1`
   - Replace token IDs
   - Format: SPATIAL.RHYTHM.STRUCTURE.TRANSFORM

2. **4D Vertices**: `[x, y, z, t]`
   - Replace hash addresses
   - Values: 0 or 1 for each dimension

3. **Path Distance**: Free transfers
   - Hamming distance = number of edges
   - Replace gas fees

4. **Network Events**: Auto evolution
   - WiFi connect → T-edge traversal
   - Network scan → X-edge traversal

5. **Quote/Unquote**: Security
   - Replace cryptographic signatures
   - Based on tesseract topology

---

## Next Steps

### Learn More
- `README_BLOCKCODE.md` - Complete system overview
- `SYSTEM_OVERVIEW.md` - Architecture diagrams
- `NETWORK_INTEGRATION.md` - Network features
- `SIMULATOR_README.md` - Simulator guide

### Try Advanced Features
```bash
# Network-triggered evolution
python examples/network_evolution_demo.py --monitor

# Interactive simulator
python blockcode_simulator.py --interactive

# Auto simulation (50 steps)
python blockcode_simulator.py --auto 50 0.2
```

### Build Your Own
```python
from blockcode_nft_client import get_blockcode_nft_client

client = get_blockcode_nft_client()

# Your code here...
```

---

## Troubleshooting

### "No module named 'blockcode_nft_client'"
```bash
# Make sure you're in the right directory
cd ~/blockcode
python your_script.py
```

### "Network bridge not available"
```
Network features require macOS or Linux.
Basic NFT operations work on all platforms.
```

### Web simulator not loading
```
Use a modern browser (Chrome, Firefox, Safari).
Check that JavaScript is enabled.
```

---

## Example Session

```bash
# 1. Run demo
python blockcode_simulator.py --demo

# 2. See output
✓ NFT minted: AB.2:4.P&B.F1 at [0, 0, 0, 0]

🌐 WiFi connect detected
   Evolving NFT: AB.2:4.P&B.F1
   [0,0,0,0] → [0,0,0,1]

📡 Network scan completed
   Moving NFT: AB.2:4.P&B.F1
   [0,0,0,1] → [1,0,0,1]

# 3. Check stats
Total NFTs: 3
Occupied Vertices: 3/16
Total Transfers: 5
```

---

## Quick Reference

### CLI Simulator Commands
- `m` - Mint NFT
- `c` - WiFi Connect
- `d` - WiFi Disconnect
- `s` - Network Scan
- `p` - Peer Join
- `v` - Visualize
- `t` - Statistics
- `q` - Quit

### Web Simulator Buttons
- 🎨 Mint NFT
- 📶 WiFi Connect
- 📵 WiFi Disconnect
- 🔍 Network Scan
- 👥 Peer Join
- 🎲 Random Event
- ▶️ Auto Run
- 🔄 Reset

---

**You're ready to go!**

Start with the simulators, explore the examples, then build your own applications.

---

Generated: 2025-01-30  
Get started in: **5 minutes**  
First command: `python blockcode_simulator.py --demo`
