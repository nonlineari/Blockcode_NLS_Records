# ASUS 4C Network Monitor - Quick Start

Fast setup guide for monitoring your ASUS 4C network with blockcode NFTs and PureData.

---

## 1. Install Tools (5 minutes)

```bash
# Install nmap (network scanner)
brew install nmap

# Install unison (file sync - optional)
brew install unison

# Install Python OSC (for PureData communication)
pip3 install python-osc
```

---

## 2. Check plugdata (Already installed)

```bash
ls ~/Documents/plugdata/
# Should show: load-meter.pd, testtone.pd, Versions/, etc.
```

---

## 3. Run Your First Scan (2 minutes)

```bash
cd ~/blockcode

# Single scan of ASUS 4C network
python network_scanner_blockcode.py --scan
```

**What happens**:
1. Scans 192.168.1.0/24 (ASUS router default range)
2. Finds active hosts
3. Checks netstat connections  
4. Creates blockcode NFT representing network state
5. Saves results to JSON file

---

## 4. Start Continuous Monitoring (1 minute)

```bash
# Monitor every 30 seconds
python network_scanner_blockcode.py --monitor

# Or faster (every 10 seconds)
python network_scanner_blockcode.py --monitor --interval 10
```

**Output**:
```
[Scan #1] 12:34:56
────────────────────────────────────────────────────────────────
🔍 Running nmap scan on 192.168.1.0/24...
  ✓ Scan complete: 5 hosts found

📡 Getting active connections via netstat...
  ✓ Found 12 active connections

🎨 Creating network scan NFT...
  ✓ NFT created: AB.3:3.P&B.F1
    Vertex: [1, 0, 0, 0]

  Summary: 12 active connections
```

---

## 5. Add PureData Audio (Optional)

### Generate Patch

```bash
python network_monitor_plugdata.py
```

Creates: `~/Documents/plugdata/network_monitor.pd`

### Open in Plugdata

```bash
open ~/Documents/plugdata/network_monitor.pd
```

### Start Monitoring

In plugdata, enable audio (DSP ON), then in another terminal:

```bash
python network_scanner_blockcode.py --monitor
```

PureData will make sounds based on network activity:
- More hosts = higher pitch
- More connections = more resonance

---

## 6. Enable Unison Sync (Optional)

```bash
# Create unison profile first
cat > ~/.unison/asus4c.prf << 'EOF'
root = ~/blockcode
root = ssh://your-backup-server//backup/RSN7C
batch = true
EOF

# Run with unison sync
python network_scanner_blockcode.py --monitor --unison
```

Syncs files when network changes detected.

---

## Common Commands

```bash
# Quick scan
python network_scanner_blockcode.py --scan

# Monitor (30s interval, default)
python network_scanner_blockcode.py --monitor

# Fast monitoring (10s)
python network_scanner_blockcode.py --monitor --interval 10

# With unison sync
python network_scanner_blockcode.py --monitor --unison

# Generate PureData patch
python network_monitor_plugdata.py
```

---

## Troubleshooting

### "nmap: command not found"
```bash
brew install nmap
```

### "Permission denied" errors
```bash
# Some nmap scans need sudo
sudo python network_scanner_blockcode.py --scan
```

### Can't find ASUS 4C network
```
The script scans common ASUS router ranges:
- 192.168.1.0/24
- 192.168.50.0/24

If your ASUS router uses different range, edit the script:
  targets = ["192.168.X.0/24"]  # Your range here
```

### PureData not receiving messages
```bash
# 1. Check PureData is running
# 2. Install python-osc: pip3 install python-osc
# 3. Check port 9000 is not blocked
```

---

## What Gets Created

After running scans:

```
blockcode_nft_rewrite/
├── scan_results_20250130_123456.json   # Scan data
├── scan_results_20250130_124530.json   # Next scan
└── ... (one file per scan)

~/Documents/plugdata/
└── network_monitor.pd                   # PureData patch

Blockcode NFTs:
  • AB.3:3.P&B.F1 at [1,0,0,0]  (network state snapshot)
  • AABB.2:4.P|B.F2 at [1,0,0,1] (evolved after change)
  • ... (one NFT per significant network event)
```

---

## Understanding the Integration

### Network Event → Blockcode Evolution

```
1. Scan ASUS 4C network
   └─► nmap finds 5 hosts

2. Create NFT
   └─► Pattern: AB.3:3.P&B.F1
       Vertex: [1, 0, 0, 0]
       Metadata: {hosts: 5, connections: 12}

3. Next scan finds 3 hosts (change!)
   └─► Evolve NFT via X-edge
       [1,0,0,0] → [0,0,0,0]

4. PureData receives OSC
   └─► Plays 300Hz tone (3 hosts × 100)
       Filter at 600Hz (12 connections × 50)

5. Unison syncs changed files
   └─► ~/blockcode ↔ backup
```

---

## Ready to Use!

```bash
# Everything is set up. Just run:
cd ~/blockcode
python network_scanner_blockcode.py --scan
```

**Total setup time**: ~10 minutes  
**Result**: ASUS 4C network monitoring with blockcode NFT evolution and PureData audio feedback

---

Generated: 2025-01-30  
Network: ASUS 4C  
Tools: nmap, netstat, unison, PureData/plugdata  
Integration: Complete and ready
