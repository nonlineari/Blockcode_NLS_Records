# Security Breach Detection System

Complete security scanner for detecting external IP routing, mesh network intrusion, and potential breaches on macOS using Signal's cryptographic protocols.

---

## Overview

This system detects:
- ✅ **External IP routing** through your local network
- ✅ **ISP mesh network intrusion** from building neighbors
- ✅ **Unknown devices** on your ASUS 4C network
- ✅ **Suspicious connections** and protocols
- ✅ **Port forwarding breaches**
- ✅ **Hardware/system compromises**

Uses **Signal's cryptographic protocols** for secure identification:
- **PQXDH**: Post-Quantum Extended Diffie-Hellman
- **X3DH**: Extended Triple Diffie-Hellman  
- **XEdDSA**: Signature scheme
- **Sesame**: Session management

---

## Quick Scan

```bash
cd ~/blockcode

# Run security scan
python security_breach_detector.py --scan
```

**Output**:
```
================================================================================
SECURITY BREACH DETECTION SCAN
================================================================================
Network: asus 4c
Subnet: 192.168.1.0/24
================================================================================

🔍 Detecting external IP routing...
   ⚠️  SUSPICIOUS ROUTES DETECTED:
      → 10.0.0.0 via 100.64.1.1
        Reason: Gateway outside local subnet

🔍 Scanning for unknown devices...
   ⚠️  UNKNOWN DEVICES:
      → 192.168.1.15 (ac:22:0b:xx:xx:xx)
        Vendor: ASUS (Router/AP)

🔍 Checking suspicious connections...
   ⚠️  SUSPICIOUS CONNECTIONS:
      → Local: 192.168.1.10.54321
        Remote: 100.64.5.10
        Threat: HIGH - Possible ISP mesh network routing

🚨 HIGH THREAT LEVEL - Immediate action recommended!

================================================================================
SCAN SUMMARY
================================================================================
Threat Level: HIGH
Total Issues: 5
External Routes: 1
Unknown Devices: 2
Suspicious Connections: 1
Port Issues: 1
================================================================================

✓ Report saved: security_scan_20250130_123456.json
```

---

## What It Detects

### 1. External IP Routing

**Problem**: External IP addresses routing through your local network

**Detection**:
```bash
netstat -rn | grep "suspicious_gateway"
```

**Indicators**:
- Gateway IPs outside your 192.168.1.x range
- Routes to 100.64.x.x (ISP CGNAT - Carrier Grade NAT)
- Unexpected default routes

**Example Breach**:
```
Destination: 0.0.0.0/0
Gateway: 100.64.1.1  ← This is ISP's internal router, NOT your ASUS router!
```

### 2. ISP Mesh Network Intrusion

**Problem**: ISP's mesh network in your building routing traffic through your router

**Detection**:
- Multiple DHCP servers on network
- MAC addresses from other apartments
- Connections to 100.64.x.x range

**Example**:
```
Your ASUS router:  192.168.1.1
Neighbor's router: 192.168.1.254 (on YOUR network!)
ISP mesh gateway:  100.64.5.1
```

### 3. Unknown Devices

**Problem**: Devices connected to your network that you don't recognize

**Detection**:
```bash
arp -an | parse_unknown_macs
```

**Checks**:
- ARP cache for all MAC addresses
- Vendor lookup (ASUS routers vs unknown devices)
- Connection patterns

### 4. Suspicious Connections

**Problem**: Your Mac connecting to unexpected IPs

**Detection**:
```bash
netstat -an | grep "ESTABLISHED"
```

**Red flags**:
- Connections to 100.64.x.x (ISP internal)
- Connections to unknown external IPs
- Unusual protocols (not HTTP/HTTPS)

### 5. Port Forwarding Breaches

**Problem**: Ports open to internet without your knowledge

**Detection**:
```bash
netstat -an -p tcp | grep "LISTEN"
```

**Dangerous**:
- Port 22 (SSH) on 0.0.0.0
- Port 3389 (RDP) on 0.0.0.0
- Port 5900 (VNC) on 0.0.0.0

### 6. System Compromises

**Problem**: macOS system-level security issues

**Checks**:
- Firewall disabled
- Unexpected kernel extensions
- VPN/tunnel interfaces you didn't create
- DNS hijacking

---

## Cryptographic Protocols

### X3DH (Extended Triple Diffie-Hellman)

**Purpose**: Secure device identification

**Keys**:
- **IK** (Identity Key): Long-term device identity
- **SPK** (Signed Prekey): Periodically rotated
- **OPK** (One-Time Prekeys): Used once, then deleted

**Usage in Scanner**:
```python
# Generate device identity
identity = detector.generate_x3dh_device_identity()

# Identity includes:
# - IK_xxxxx (your device's identity)
# - SPK_xxxxx (signed prekey)
# - OPK_xxxxx (one-time prekeys for secure handshakes)
```

### PQXDH (Post-Quantum X3DH)

**Purpose**: Quantum-resistant security

**Components**:
- **Classical**: Curve25519 (current security)
- **Post-Quantum**: Kyber-1024 (quantum resistance)
- **Combined**: Both secrets mixed in KDF

**Protection**:
- Against quantum computers (future threat)
- "Harvest now, decrypt later" attacks
- Forward secrecy even if quantum computer breaks classical crypto

**Usage**:
```python
# Create quantum-resistant channel
channel = detector.create_pqxdh_secure_channel(remote_device)

# Channel provides:
# - Classical DH security (today)
# - Post-quantum KEM security (future-proof)
```

### XEdDSA (Signature Scheme)

**Purpose**: Sign data using X25519/X448 keys

**Features**:
- Compatible with DH keys
- Same key for signing and key exchange
- Randomized signatures

### Sesame (Session Management)

**Purpose**: Manage sessions across multiple devices

**Features**:
- Active/inactive session lists
- Automatic session convergence
- Handles device add/remove
- Message retry support

---

## Docker Deployment

### Build Container

```bash
cd ~/blockcode

# Build image
docker build -t blockcode-security .

# Run scan
docker run --rm --network host --privileged blockcode-security

# Run continuous monitoring
docker run -d --network host --privileged \
  -v $(pwd)/data:/app/data \
  -e SCAN_INTERVAL=60 \
  --name security-monitor \
  blockcode-security python security_breach_detector.py --monitor
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f security-scanner

# Stop services
docker-compose down
```

**Services**:
1. **security-scanner**: Breach detection
2. **network-scanner**: Network monitoring
3. **blockcode-service**: NFT service

---

## Breach Response Workflow

### If Breach Detected

```
1. High threat level detected
   ↓
2. Save scan report immediately
   ↓
3. Check report for specific issues:
   - External routes? → Check router admin panel
   - Unknown devices? → Check ASUS device list
   - ISP mesh routing? → Contact ISP
   - Open ports? → Check firewall rules
   ↓
4. Take immediate actions (see below)
```

### Immediate Actions

```bash
# 1. Enable firewall
sudo defaults write /Library/Preferences/com.apple.alf globalstate -int 1

# 2. Check router settings
open http://192.168.1.1  # ASUS router admin

# 3. Disconnect suspicious devices (in router admin)

# 4. Change router password

# 5. Disable WPS (in router settings)

# 6. Enable MAC filtering (in router settings)

# 7. Continuous monitoring
python security_breach_detector.py --monitor
```

---

## Understanding the Threats

### ISP Mesh Network Routing

**What it is**:
```
Your Building:
├─ Apartment 1: You (ASUS 4C router)
├─ Apartment 2: Neighbor (their router)
└─ ISP Mesh: 100.64.x.x gateway

Problem:
  ISP mesh allows Apartment 2 → ISP gateway → Your network
  
  Your traffic: Mac → ASUS router → ISP mesh → Neighbor's network
  Neighbor's traffic: Their router → ISP mesh → YOUR router → Internet
```

**Detection**:
- Routes to 100.64.x.x range
- Multiple DHCP servers
- Unknown MAC addresses

**Fix**:
- Disable ISP mesh features on router
- Use separate VLAN
- Contact ISP to isolate your connection

### External IP in Local Network

**What it is**:
```
Normal:
  Your Mac → 192.168.1.1 (ASUS) → ISP → Internet

Compromised:
  Your Mac → 192.168.1.1 (ASUS) → 100.64.x.x (ISP internal) → Building mesh → Neighbor

  OR

  Your Mac → Fake DHCP (neighbor's router) → Neighbor's network
```

**Detection**:
- `netstat -rn` shows unexpected gateways
- ARP cache shows duplicate IPs
- Routing table has ISP internal ranges

---

## Cryptographic Protocol Integration

### Device Identification (X3DH)

```python
from protocols.x3dh_protocol import X3DHProtocol

# Generate identity for your Mac
x3dh = X3DHProtocol()
identity = x3dh.generate_identity_key()
signed_prekey = x3dh.generate_signed_prekey(identity)
one_time_keys = x3dh.generate_one_time_prekeys(10)

# Create bundle
bundle = x3dh.create_prekey_bundle(identity, signed_prekey, one_time_keys)

# Use for secure device identification in scans
```

### Quantum-Resistant Security (PQXDH)

```python
from protocols.pqxdh_protocol import PQXDHProtocol

# Generate quantum-resistant keys
pqxdh = PQXDHProtocol()
pq_identity = pqxdh.generate_pq_identity_keys()
pq_prekey = pqxdh.generate_pq_signed_prekey(pq_identity)

# Establish secure channel (quantum-resistant)
shared_key, message = pqxdh.perform_pqxdh_agreement(alice_keys, bob_bundle)

# Now quantum computers can't break the encryption
```

### Session Management (Sesame)

```python
from protocols.sesame_session import SesameSession

# Create session manager
sesame = SesameSession(user_id="your_mac", device_id="main")

# Track devices
sesame.create_user_record("remote_device", identity_key)
sesame.create_device_record("remote_device", "device_1", device_key)

# Insert session
sesame.insert_session("remote_device", "device_1", session_data)

# Manage multi-device communication securely
```

---

## Container Deployment

### Standard Protocol Endpoints

```
Container exposes:
  - Port 8080: HTTP API for scan results
  - Port 9000: OSC for PureData callbacks
  
Environment variables:
  - NETWORK_NAME: Your network name
  - SUBNET: Your subnet (192.168.1.0/24)
  - ENABLE_PQXDH: true/false
  - ENABLE_X3DH: true/false
  - SCAN_INTERVAL: Seconds between scans
```

### Running in Container

```bash
# Build
docker build -t blockcode-security .

# Run single scan
docker run --rm --network host --privileged blockcode-security

# Run continuous monitoring
docker run -d \
  --network host \
  --privileged \
  --name security-monitor \
  -v $(pwd)/data:/app/data \
  -e SCAN_INTERVAL=60 \
  blockcode-security python security_breach_detector.py --monitor

# View logs
docker logs -f security-monitor

# Export scan results
docker cp security-monitor:/app/scan_results ./
```

---

## Files Created

```
blockcode_nft_rewrite/
├── security_breach_detector.py        (550 lines) - Main scanner
├── protocols/
│   ├── x3dh_protocol.py               (200 lines) - X3DH implementation
│   ├── pqxdh_protocol.py              (250 lines) - PQXDH implementation
│   └── sesame_session.py              (200 lines) - Sesame implementation
├── Dockerfile                         (40 lines) - Container definition
├── docker-compose.yml                 (50 lines) - Multi-container setup
├── requirements_security.txt          (15 lines) - Dependencies
└── SECURITY_BREACH_DETECTION.md       (This file)
```

---

## Next Steps

### Immediate (Now)
```bash
# 1. Run security scan
python security_breach_detector.py --scan

# 2. Check the report
cat security_scan_*.json

# 3. If threats found, take action (see Immediate Actions above)
```

### Short-term (Today)
```bash
# 1. Build container
docker build -t blockcode-security .

# 2. Run containerized scan
docker run --rm --network host --privileged blockcode-security

# 3. Start continuous monitoring
docker-compose up -d
```

### Long-term (This Week)
- [ ] Review all scan reports
- [ ] Configure router security
- [ ] Set up continuous monitoring
- [ ] Integrate with alerting system

---

## Recommended Security Settings

### ASUS Router (192.168.1.1)

```
Login to router admin panel:
1. Navigate to http://192.168.1.1
2. Login with admin credentials

Security settings:
  ✓ Enable WPA3 (or WPA2 minimum)
  ✓ Disable WPS
  ✓ Enable MAC address filtering
  ✓ Disable remote management
  ✓ Disable UPnP
  ✓ Enable firewall
  ✓ Disable guest network (if not needed)
  ✓ Change default admin password
  ✓ Update firmware
```

### macOS Firewall

```bash
# Enable firewall
sudo defaults write /Library/Preferences/com.apple.alf globalstate -int 1

# Check firewall status
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --getglobalstate

# Enable stealth mode
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --setstealthmode on
```

---

## Threat Levels Explained

### LOW
- 0-1 issues found
- Likely false positives
- No immediate action needed
- Continue monitoring

### MEDIUM
- 2-4 issues found
- Investigate each issue
- Review router settings
- Check device list

### HIGH
- 5+ issues found
- **Immediate action required**
- Likely breach or intrusion
- Follow breach response workflow

### CRITICAL
- Open dangerous ports (SSH, RDP, VNC)
- Firewall disabled
- Multiple DHCP servers (rogue router)
- **Disconnect from network immediately**

---

## Understanding 100.64.x.x Addresses

### What is CGNAT?

**Carrier Grade NAT (100.64.0.0/10)**:
- ISPs use this for internal routing
- Allows multiple customers to share public IPs
- **Should NOT appear in your local routing table**

### Why It's Suspicious

```
Normal routing:
  Your Mac → 192.168.1.1 (ASUS) → Public IP → Internet

Suspicious routing:
  Your Mac → 192.168.1.1 → 100.64.x.x → ISP mesh → Building network

This means:
  - Traffic might go through neighbors
  - ISP can see all your local traffic
  - Possible privacy breach
```

---

## Protocol Details

### X3DH Key Agreement

```
Alice (You)                    Bob (Remote Device)
    │                                  │
    │  1. Fetch prekey bundle          │
    │◄─────────────────────────────────│
    │     IKB, SPKB, OPK                │
    │                                  │
    │  2. Generate ephemeral EKA       │
    │                                  │
    │  3. Calculate DH1, DH2, DH3, DH4 │
    │     DH1 = DH(IKA, SPKB)          │
    │     DH2 = DH(EKA, IKB)           │
    │     DH3 = DH(EKA, SPKB)          │
    │     DH4 = DH(EKA, OPK)           │
    │                                  │
    │  4. SK = KDF(DH1||DH2||DH3||DH4) │
    │                                  │
    │  5. Send initial message         │
    │──────────────────────────────────►│
    │     IKA, EKA, encrypted          │
    │                                  │
    │                                  │  6. Calculate same SK
    │                                  │  7. Decrypt message
```

### PQXDH Enhancement

```
Same as X3DH, but adds:

  Classical Security:
    DH1, DH2, DH3, DH4 (as above)
  
  Post-Quantum Security:
    (CT, SS) = PQKEM-ENC(PQPKB)  ← Kyber-1024 encapsulation
  
  Combined:
    SK = KDF(DH1 || DH2 || DH3 || DH4 || SS)
                                         ^^^
                                   Post-quantum
                                   shared secret
```

---

## Quick Reference

### Commands

```bash
# Security scan
python security_breach_detector.py --scan

# Continuous monitoring
python security_breach_detector.py --monitor

# With Docker
docker-compose up -d

# View scan results
cat security_scan_*.json
```

### Files to Check

```bash
# Routing table
netstat -rn

# ARP cache (connected devices)
arp -an

# Active connections
netstat -an | grep ESTABLISHED

# Listening ports
netstat -an | grep LISTEN

# Firewall status
defaults read /Library/Preferences/com.apple.alf globalstate
```

---

## Integration with Blockcode NFTs

The security scanner integrates with blockcode NFTs:

```python
# Security scan triggers NFT evolution
scan_result = detector.run_full_security_scan()

if scan_result["threat_level"] == "HIGH":
    # Evolve NFT to "alert" state via T-edge
    nft_client.propagate_temporal(
        pattern_code="SECURITY.SCAN.F1",
        from_vertex=[0, 0, 0, 0],
        to_vertex=[0, 0, 0, 1],  # Move through time
        fold_operation="F_BREACH_DETECTED"
    )
```

---

**Status**: ✅ Complete security scanner with cryptographic protocols  
**Protocols**: X3DH, PQXDH, XEdDSA, Sesame  
**Deployment**: Docker container ready  
**Run Now**: `python security_breach_detector.py --scan`
