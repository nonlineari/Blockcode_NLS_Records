# Protocol Knockout Management Guide

Complete guide for identifying .NET protocols and knocking out .lib, .sol, .h files and SSH connections.

---

## Overview

```
Network Management Flow:
1. Identify .NET protocols       (ports 5000, 8080, etc.)
2. Identify SSH connections      (port 22)
3. Scan for blocked file types   (.lib, .sol, .h)
4. Knockout (block) protocols    (firewall rules)
5. Quarantine blocked files      (move to safe location)
```

---

## Quick Start

### Step 1: Scan Network

```bash
cd ~/blockcode

# Identify all protocols and files
python protocol_knockout_manager.py --scan
```

**Output**:
```
🔍 Identifying .NET protocol traffic...
   ✓ Found 2 .NET protocol connections
   
   .NET Protocols Detected:
      → ASP.NET Core (HTTP) on port 5000
        127.0.0.1.5000 ↔ 192.168.1.15.54321

🔍 Identifying SSH protocol connections...
   ✓ Found 3 SSH connections
   
   Active SSH Connections:
      → 192.168.1.10.22 ↔ 192.168.1.15.52341
        State: ESTABLISHED

🔍 Scanning for blocked file types (.lib, .sol, .h)...
   ✓ Found 5 recently accessed blocked files
   
   Blocked File Types Detected:
      → contract.sol
        Extension: .sol, Age: 2.3h
      → library.lib
        Extension: .lib, Age: 5.1h
```

### Step 2: Block SSH (Dry Run)

```bash
# Preview what would be blocked (safe)
python protocol_knockout_manager.py --knockout-ssh
```

**Output**:
```
🔨 Knocking out SSH protocol...
   Target: all SSH (port 22)
   [DRY RUN] Would execute:
      sudo pfctl -e
      echo 'block drop from any to any port 22' | sudo pfctl -a blockcode -f -
```

### Step 3: Execute Knockout (Real)

```bash
# Actually block SSH (requires sudo)
python protocol_knockout_manager.py --knockout-ssh --execute
```

**Output**:
```
🔨 Knocking out SSH protocol...
   ✓ SSH protocol knocked out: all SSH (port 22)
```

---

## Commands Reference

### Scanning

```bash
# Scan for all protocols and files
python protocol_knockout_manager.py --scan

# Exports to: protocol_knockout_YYYYMMDD_HHMMSS.json
```

### Blocking (Dry Run - Safe)

```bash
# Preview SSH block
python protocol_knockout_manager.py --knockout-ssh

# Preview .NET block
python protocol_knockout_manager.py --knockout-dotnet

# Preview all blocks
python protocol_knockout_manager.py --knockout-all
```

### Blocking (Execute - Requires sudo)

```bash
# Actually block SSH
python protocol_knockout_manager.py --knockout-ssh --execute

# Actually block .NET
python protocol_knockout_manager.py --knockout-dotnet --execute

# Block everything
python protocol_knockout_manager.py --knockout-all --execute
```

### Monitoring

```bash
# Monitor only (no auto-blocking)
python protocol_knockout_manager.py --monitor

# Monitor and auto-block
python protocol_knockout_manager.py --monitor --auto-block
```

### Unblocking

```bash
# Remove all blocks (dry run)
python protocol_knockout_manager.py --remove-blocks

# Actually remove all blocks
python protocol_knockout_manager.py --remove-blocks --execute
```

---

## What Gets Blocked

### .NET Protocols

| Port | Service | Action |
|------|---------|--------|
| 5000 | ASP.NET Core HTTP | BLOCK |
| 5001 | ASP.NET Core HTTPS | BLOCK |
| 8080 | .NET Remoting | BLOCK |
| 8081 | .NET Remoting (alt) | BLOCK |
| 50051 | gRPC (.NET) | BLOCK |

**Firewall rule**:
```
block drop from any to any port 5000
block drop from any to any port 5001
block drop from any to any port 8080
block drop from any to any port 8081
block drop from any to any port 50051
```

### SSH Protocol

| Port | Service | Action |
|------|---------|--------|
| 22 | SSH | BLOCK |

**Firewall rule**:
```
block drop from any to any port 22
```

**Warning**: This blocks ALL SSH, including:
- Your own SSH connections
- Git over SSH
- Remote server access

**Better option**: Block specific IPs only
```bash
# Block SSH from specific IP
python protocol_knockout_manager.py --knockout-ssh 192.168.1.15 --execute
```

### File Types (.lib, .sol, .h)

| Extension | Description | Action |
|-----------|-------------|--------|
| `.lib` | Static library files | QUARANTINE |
| `.sol` | Solidity smart contracts | QUARANTINE |
| `.h` | C/C++ header files | QUARANTINE |

**Quarantine location**:
```
~/quarantine_blocked_files/
  ├── contract.sol
  ├── library.lib
  └── header.h
```

---

## Technical Implementation

### macOS Firewall (pf)

**Enable pf**:
```bash
sudo pfctl -e
```

**Add blocking rule**:
```bash
echo "block drop from any to any port 22" | sudo pfctl -a blockcode -f -
```

**View active rules**:
```bash
sudo pfctl -s rules -a blockcode
```

**Remove all rules**:
```bash
sudo pfctl -a blockcode -F all
```

**Disable pf** (careful!):
```bash
sudo pfctl -d
```

### File Quarantine

**Process**:
```python
1. Scan directories for .lib, .sol, .h files
2. Check modification time (last 24 hours)
3. Move to ~/quarantine_blocked_files/
4. Log quarantine action
```

**Restore quarantined file**:
```bash
# Files are in:
ls ~/quarantine_blocked_files/

# Move back manually
mv ~/quarantine_blocked_files/file.lib ~/Downloads/
```

---

## Use Cases

### Use Case 1: Block External SSH Access

**Scenario**: You detect SSH connections from external IPs

```bash
# 1. Identify SSH connections
python protocol_knockout_manager.py --scan

# 2. Block specific external IP
python protocol_knockout_manager.py --knockout-ssh 203.0.113.15 --execute

# 3. Verify
sudo pfctl -s rules -a blockcode
```

### Use Case 2: Block .NET Protocols from Building Mesh

**Scenario**: ISP mesh network has .NET services accessing your network

```bash
# 1. Identify .NET protocols
python protocol_knockout_manager.py --scan

# 2. Block all .NET ports
python protocol_knockout_manager.py --knockout-dotnet --execute

# 3. Monitor for new .NET connections
python protocol_knockout_manager.py --monitor
```

### Use Case 3: Quarantine Suspicious Files

**Scenario**: .sol (Solidity) or .lib files appeared in Downloads

```bash
# 1. Scan for blocked files
python protocol_knockout_manager.py --scan

# 2. Review detected files in JSON report

# 3. Quarantine them
# Edit script to set dry_run=False for quarantine
```

### Use Case 4: Continuous Protection

**Scenario**: Monitor and auto-block suspicious protocols

```bash
# Monitor with auto-blocking enabled
python protocol_knockout_manager.py --monitor --auto-block

# This will:
#  - Scan every 30 seconds
#  - Automatically block detected .NET protocols
#  - Automatically block SSH from external IPs
#  - Automatically quarantine .lib/.sol/.h files
```

---

## Integration with Security Scanner

### Combined Workflow

```bash
# 1. Run security breach detector
python security_breach_detector.py --scan

# 2. If breaches found, run protocol knockout
python protocol_knockout_manager.py --scan

# 3. Block identified threats
python protocol_knockout_manager.py --knockout-all --execute
```

### Automated Pipeline

```python
from security_breach_detector import SecurityBreachDetector
from protocol_knockout_manager import ProtocolKnockoutManager

# Scan for breaches
detector = SecurityBreachDetector()
report = detector.run_full_security_scan()

# If threats found, knockout protocols
if report["threat_level"] in ["HIGH", "CRITICAL"]:
    manager = ProtocolKnockoutManager()
    manager.create_firewall_rules(['ssh', 'dotnet'], dry_run=False)
    
    # Quarantine suspicious files
    files = manager.scan_for_blocked_files()
    if files:
        manager.quarantine_blocked_files(files, dry_run=False)
```

---

## File Type Details

### .lib Files (Static Libraries)

**What they are**:
- Compiled library code
- Used in C/C++/.NET development
- Can contain malicious code

**Why block**:
- Unexpected .lib files could be malware
- Library injection attacks
- Supply chain compromise

**Legitimate uses**:
- Software development
- Compiling programs

**Recommendation**: Block unless you're actively developing

### .sol Files (Solidity Smart Contracts)

**What they are**:
- Ethereum smart contract source code
- Used for blockchain/crypto development

**Why block**:
- Could be cryptocurrency mining scripts
- Potential scam/fraud contracts
- Unauthorized crypto operations

**Legitimate uses**:
- Blockchain development
- DeFi projects

**Recommendation**: Block unless you work with blockchain

### .h Files (C/C++ Headers)

**What they are**:
- C/C++ header files
- Define interfaces and structures

**Why block**:
- Can be used to compile exploits
- Kernel extension development
- Low-level system access

**Legitimate uses**:
- C/C++ development
- Compiling software

**Recommendation**: Block unless you're a developer

---

## Safety Considerations

### Before Blocking

**⚠️  IMPORTANT**: Blocking can break legitimate services

**Check before blocking SSH**:
- Do you use SSH for remote servers?
- Do you use Git over SSH?
- Do you have SSH keys for work?

**Check before blocking .NET**:
- Do you run .NET applications?
- Do you use Visual Studio?
- Do you develop .NET software?

**Check before blocking files**:
- Are you a developer?
- Do you need .lib/.h files for compilation?
- Do you work with blockchain (.sol files)?

### Dry Run First

**ALWAYS** run with dry-run first:
```bash
# Safe - shows what would happen
python protocol_knockout_manager.py --knockout-all

# Dangerous - actually blocks
python protocol_knockout_manager.py --knockout-all --execute
```

### Undo Blocks

**If you blocked too much**:
```bash
# Remove all firewall rules
python protocol_knockout_manager.py --remove-blocks --execute

# Or manually
sudo pfctl -a blockcode -F all

# Restore quarantined files
mv ~/quarantine_blocked_files/* ~/Downloads/
```

---

## Container Deployment

### Run in Docker

```bash
# Build
docker build -t protocol-knockout .

# Scan mode
docker run --rm --network host --privileged protocol-knockout \
  python protocol_knockout_manager.py --scan

# Monitor mode
docker run -d --network host --privileged \
  -v $(pwd)/data:/app/data \
  --name protocol-monitor \
  protocol-knockout \
  python protocol_knockout_manager.py --monitor

# With auto-blocking (dangerous!)
docker run -d --network host --privileged \
  --name protocol-blocker \
  protocol-knockout \
  python protocol_knockout_manager.py --monitor --auto-block
```

---

## Firewall Rules Explained

### macOS pf (Packet Filter)

**Structure**:
```
action direction [log] [quick] [on interface] \
       [af] [proto protocol] \
       [from src_addr [port src_port]] [to dst_addr [port dst_port]] \
       [flags tcp_flags] [state]
```

**Our rules**:
```bash
# Block SSH
block drop from any to any port 22

# Block .NET port
block drop from any to any port 5000

# Block specific IP
block drop from 192.168.50.1 to any
```

**Anchor**: `blockcode`
- Rules are stored in "blockcode" anchor
- Easy to add/remove as a group
- Doesn't conflict with other rules

---

## Advanced Usage

### Block Specific External Network

```python
from protocol_knockout_manager import ProtocolKnockoutManager

manager = ProtocolKnockoutManager()

# Block entire 192.168.50.x subnet (ISP mesh)
# Custom implementation:
command = "block drop from 192.168.50.0/24 to any"
# Execute with pfctl...
```

### Integration with Blockcode NFTs

```python
# Create NFT when protocol is knocked out
nft_client.mint_nft(
    pattern_code="KNOCKOUT.SSH.192_168_50_1.F1",
    vertex=[0, 0, 1, 0],  # Security event at z=1
    owner_pattern="SECURITY.MANAGER.F0",
    metadata={
        "action": "knockout",
        "protocol": "SSH",
        "target": "192.168.50.1",
        "timestamp": datetime.now().isoformat()
    }
)

# NFT tracks security actions
# Transfer history = audit log
```

---

## Example Session

```bash
$ python protocol_knockout_manager.py --scan

================================================================================
Protocol Knockout Manager
================================================================================

🔍 Identifying .NET protocol traffic...
   ✓ Found 2 .NET protocol connections

   .NET Protocols Detected:
      → ASP.NET Core (HTTP) on port 5000
        127.0.0.1.5000 ↔ 192.168.1.15.54321

🔍 Identifying SSH protocol connections...
   ✓ Found 3 SSH connections

   Active SSH Connections:
      → 192.168.50.1.22 ↔ 192.168.1.10.52341  ← EXTERNAL!
        State: ESTABLISHED

🔍 Scanning for blocked file types (.lib, .sol, .h)...
   ✓ Found 2 recently accessed blocked files

   Blocked File Types Detected:
      → malicious.sol
        Extension: .sol, Age: 0.5h
      → unknown.lib
        Extension: .lib, Age: 1.2h

✓ Report saved: protocol_knockout_20260205_123456.json

================================================================================
SUMMARY
================================================================================
.NET protocols: 2
SSH connections: 3 (1 from external IP!)
Blocked files: 2
Total: 7
================================================================================

$ python protocol_knockout_manager.py --knockout-all --execute

🔨 Knocking out SSH protocol...
   ✓ SSH protocol knocked out: all SSH (port 22)

🔨 Knocking out .NET protocol on port 5000...
   ✓ .NET protocol knocked out on port 5000

🔨 Knocking out .NET protocol on port 5001...
   ✓ .NET protocol knocked out on port 5001

[... blocks all .NET ports ...]

🔒 Quarantining blocked files...
   ✓ Quarantined 2 files to ~/quarantine_blocked_files

✓ All protocols knocked out!
```

---

## Files Created

```
blockcode_nft_rewrite/
├── protocol_knockout_manager.py       (650 lines) ← Main manager
├── PROTOCOL_KNOCKOUT_GUIDE.md         (This file)
│
└── Generated during operation:
    ├── protocol_knockout_*.json       (Scan reports)
    └── ~/quarantine_blocked_files/    (Quarantined files)
```

---

## Integration Points

### 1. With Security Scanner

```python
# security_breach_detector.py finds threats
# protocol_knockout_manager.py blocks them

# Combined workflow:
scan → detect breach → knockout protocols → secure network
```

### 2. With Blockcode NFTs

```python
# Each knockout creates an NFT
knockout_action → create_nft(action_metadata)

# NFT tracks:
#  - What was blocked
#  - When it was blocked
#  - Why it was blocked
#  - Who initiated block
```

### 3. With Docker Container

```yaml
# docker-compose.yml includes protocol-knockout service
services:
  protocol-knockout:
    build: .
    network_mode: host
    privileged: true
    command: python protocol_knockout_manager.py --monitor --auto-block
```

---

## Recommendations for Your Situation

Based on your security scan results (192.168.50.x routing, external devices):

### Recommended Actions

```bash
# 1. Block external SSH from 192.168.50.x subnet
sudo pfctl -e
echo "block drop from 192.168.50.0/24 to any port 22" | sudo pfctl -a blockcode -f -

# 2. Block all .NET protocols (if you don't use them)
python protocol_knockout_manager.py --knockout-dotnet --execute

# 3. Quarantine any .sol/.lib files (likely suspicious in your case)
python protocol_knockout_manager.py --scan
# Then manually quarantine files listed

# 4. Monitor continuously
python protocol_knockout_manager.py --monitor
```

### Network Isolation Strategy

```
Layer 1: Block external subnet entirely
  block drop from 192.168.50.0/24 to any
  block drop from any to 192.168.50.0/24

Layer 2: Block specific protocols
  block drop from any to any port 22    (SSH)
  block drop from any to any port 5000  (.NET)

Layer 3: Quarantine file types
  Move .lib, .sol, .h to quarantine
  
Layer 4: Monitor continuously
  python protocol_knockout_manager.py --monitor --auto-block
```

---

## Complete Command Reference

```bash
# Scan everything
python protocol_knockout_manager.py --scan

# Knockout SSH (dry run)
python protocol_knockout_manager.py --knockout-ssh

# Knockout SSH (execute)
python protocol_knockout_manager.py --knockout-ssh --execute

# Knockout .NET (dry run)
python protocol_knockout_manager.py --knockout-dotnet

# Knockout .NET (execute)
python protocol_knockout_manager.py --knockout-dotnet --execute

# Knockout everything (dry run)
python protocol_knockout_manager.py --knockout-all

# Knockout everything (execute)
python protocol_knockout_manager.py --knockout-all --execute

# Monitor (manual blocking)
python protocol_knockout_manager.py --monitor

# Monitor (auto-block)
python protocol_knockout_manager.py --monitor --auto-block

# Remove all blocks (dry run)
python protocol_knockout_manager.py --remove-blocks

# Remove all blocks (execute)
python protocol_knockout_manager.py --remove-blocks --execute

# Check active blocks
sudo pfctl -s rules -a blockcode
```

---

## Troubleshooting

### "Permission denied"
```bash
# Add sudo for firewall operations
sudo python protocol_knockout_manager.py --knockout-ssh --execute
```

### "pf rules not taking effect"
```bash
# Check if pf is enabled
sudo pfctl -s info

# Enable pf
sudo pfctl -e

# Reload rules
sudo pfctl -a blockcode -F all
sudo pfctl -a blockcode -f /path/to/rules
```

### "Blocked myself out"
```bash
# Remove all blocks immediately
sudo pfctl -a blockcode -F all

# Or disable pf entirely (nuclear option)
sudo pfctl -d
```

### "Can't find .sol files"
```bash
# .sol files are Solidity smart contracts
# Usually in blockchain development projects
# Check: ~/Documents/blockchain/ or similar
```

---

## Security Best Practices

### 1. Always Dry Run First
```bash
# GOOD: Preview first
python protocol_knockout_manager.py --knockout-ssh

# BAD: Execute without checking
python protocol_knockout_manager.py --knockout-ssh --execute
```

### 2. Block Specific IPs, Not All Traffic
```bash
# GOOD: Block specific external IP
block drop from 192.168.50.1 to any port 22

# BAD: Block all SSH (breaks your own usage)
block drop from any to any port 22
```

### 3. Keep Audit Log
```bash
# Save all knockout actions
python protocol_knockout_manager.py --scan > knockout_log.txt

# Review before executing
cat knockout_log.txt
```

### 4. Test Connectivity After Blocking
```bash
# After blocking, test:
ssh your-server.com  # Should work if blocked external only
git push  # Should work if Git uses HTTPS
curl https://api.example.com  # Should work if HTTP/HTTPS not blocked
```

---

## Conclusion

Complete protocol knockout system created:

✅ **Identifies** .NET protocols on network  
✅ **Detects** SSH connections  
✅ **Scans** for .lib, .sol, .h files  
✅ **Blocks** protocols via macOS firewall  
✅ **Quarantines** blocked file types  
✅ **Monitors** continuously  
✅ **Integrates** with security scanner  
✅ **Containerized** for deployment  

**Use with caution** - blocking can break legitimate services!

---

**Status**: ✅ Complete and ready  
**Run**: `python protocol_knockout_manager.py --scan`  
**Docs**: See PROTOCOL_KNOCKOUT_GUIDE.md
