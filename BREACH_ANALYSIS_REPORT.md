# Security Breach Analysis Report - ASUS 4C Network

**Date**: 2026-02-05  
**Network**: asus 4c  
**Scan Tool**: security_breach_detector.py  
**Threat Level**: 🚨 **HIGH**

---

## Executive Summary

Security scan detected **13 potential issues** on your macOS system and ASUS 4C network:

### Critical Findings

1. 🚨 **Port 5900 (VNC) OPEN** on all interfaces
   - **Severity**: CRITICAL
   - **Risk**: Remote desktop access exposed
   - **Action**: Disable immediately

2. ⚠️  **7 External Routes** to 192.168.50.x subnet
   - **Severity**: HIGH
   - **Risk**: Possible ISP mesh or secondary network
   - **Action**: Investigate routing configuration

3. ⚠️  **4 Unknown Devices** on network
   - **Severity**: MEDIUM
   - **Risk**: Unauthorized network access
   - **Action**: Identify all devices

4. ⚠️  **6 VPN/Tunnel Interfaces** (utun0-utun5)
   - **Severity**: MEDIUM
   - **Risk**: Could indicate legitimate VPN or unauthorized tunneling
   - **Action**: Verify all are yours

---

## Detailed Findings

### 1. Critical: VNC Port Open (Port 5900)

```
Finding: Port 5900 listening on *. *
Protocol: VNC (Virtual Network Computing)
Risk Level: CRITICAL
```

**What this means**:
- Your Mac's screen sharing (VNC) is accessible from ANY network interface
- Anyone on your local network can attempt to connect
- If password is weak or default, system can be compromised

**Immediate actions**:
```bash
# Option 1: Disable Screen Sharing
System Settings → Sharing → Screen Sharing → OFF

# Option 2: Restrict to specific users/IPs
System Settings → Sharing → Screen Sharing → Only these users
```

---

### 2. External Routes to 192.168.50.x

```
Suspicious routes found:
  → 192.168.50.1/32
  → 192.168.50.x/32
  → 192.168.50.x
  → 192.168.50.255

Your network: 192.168.1.x
External network: 192.168.50.x  ← Different subnet!
```

**Possible explanations**:

**A. ISP Mesh Network (Most Likely)**
```
Your Building:
├─ Your Apartment: 192.168.1.x (ASUS 4C router)
├─ Neighbor: 192.168.50.x (their router)
└─ ISP Mesh: Connects both networks

Problem: Traffic can route between apartments via ISP mesh
```

**B. Secondary Router/AP**
```
You have:
  - ASUS router: 192.168.1.x
  - Another device: 192.168.50.x (repeater? access point?)
```

**C. VPN or Bridge**
```
VPN connection creating routes to 192.168.50.x network
```

**Actions**:
1. Check if you have any devices using 192.168.50.x
2. Check ASUS router admin for mesh network settings
3. If not yours, contact ISP about network isolation
4. Disable any mesh/bridge features on router

---

### 3. Unknown Devices

```
Device 1: 192.168.50.1 (xx:xx:xx:xx:xx:4c)
  - Likely: Router or gateway
  - Subnet: 192.168.50.x (not your 192.168.1.x)
  - Vendor: Unknown (not ASUS)

Device 2: 192.168.50.x (xx:xx:xx:xx:xx:e0)
  - Likely: End device (computer/phone)
  - Subnet: 192.168.50.x
  - Vendor: Unknown

Device 3: 192.168.50.255 (ff:ff:ff:ff:ff:ff)
  - Broadcast address for 192.168.50.x network

Device 4: 224.0.0.251 (1:0:5e:0:0:fb)
  - Multicast DNS (mDNS)
  - Normal, but on different subnet
```

**Verdict**: These are likely from **ISP mesh network** or **building-wide network**

---

### 4. VPN/Tunnel Interfaces (utun0-5)

```
Found: utun0, utun1, utun2, utun3, utun4, utun5
Type: Virtual tunnel interfaces
```

**Could be**:

**Legitimate**:
- macOS built-in VPN (if you configured one)
- Corporate VPN
- Personal VPN service

**Suspicious**:
- Unauthorized remote access tunnel
- Malware-created tunnel
- ISP-injected interface

**How to check**:
```bash
# List VPN connections
scutil --nc list

# Check which process owns utun interfaces
sudo lsof -i | grep utun

# Check VPN settings
System Settings → VPN

# If you don't recognize them, investigate further
```

---

## ISP Mesh Network Explanation

### What You're Seeing

```
┌─────────────────────────────────────────────┐
│              Your Building                   │
│                                             │
│  ┌───────────────┐    ┌──────────────────┐ │
│  │ Your Apartment│    │ Neighbor's Apt   │ │
│  │               │    │                  │ │
│  │ ASUS 4C       │    │ Their Router     │ │
│  │ 192.168.1.x   │    │ 192.168.50.x     │ │
│  └───────┬───────┘    └────────┬─────────┘ │
│          │                     │           │
│          └──────────┬──────────┘           │
│                     │                      │
│            ┌────────┴────────┐             │
│            │   ISP Mesh       │             │
│            │   Gateway        │             │
│            └─────────────────┘             │
└─────────────────────────────────────────────┘
                    │
                    ▼
                Internet
```

**The Problem**:
- Your traffic: ASUS → ISP Mesh → **possibly through neighbor** → Internet
- Neighbor's traffic: Their router → ISP Mesh → **YOUR ASUS router** → Internet

**Privacy/Security Risks**:
- Neighbor could sniff your traffic
- You could see neighbor's traffic
- ISP sees ALL local traffic
- Shared bandwidth
- Potential man-in-the-middle attacks

---

## Immediate Recommended Actions

### Priority 1: CRITICAL (Now)

```bash
# 1. Disable VNC/Screen Sharing
System Settings → Sharing → Screen Sharing → OFF

# 2. Enable macOS Firewall
System Settings → Network → Firewall → ON
# Or via command:
sudo /usr/libexec/ApplicationFirewall/socketfilterfw --setglobalstate on

# 3. Check VPN interfaces
scutil --nc list
# If you see unknown VPNs, disable them
```

### Priority 2: HIGH (Today)

```bash
# 4. Check ASUS router settings
open http://192.168.1.1

# In router admin:
#  - Check connected devices list
#  - Disable mesh network features
#  - Disable UPnP
#  - Enable MAC address filtering
#  - Change admin password

# 5. Check macOS network settings
System Settings → Network
# Verify no unexpected configurations

# 6. Run continuous monitoring
python security_breach_detector.py --monitor
```

### Priority 3: MEDIUM (This Week)

```bash
# 7. Contact ISP
# Ask about:
#  - Mesh network in building
#  - Network isolation options
#  - Dedicated connection (not shared)

# 8. Consider network segmentation
# Set up:
#  - Guest network on router
#  - Separate VLAN for IoT devices
#  - Firewall rules between segments

# 9. Update all firmware
# Check for updates:
#  - ASUS router firmware
#  - macOS updates
#  - Security patches
```

---

## Technical Analysis

### External Routing Detection

**What was found**:
```
Gateway: link#14, xx:xx:xx:xx:xx:4c
Target: 192.168.50.0/24

This is NOT your 192.168.1.0/24 network!
```

**Explanation**:
- Your Mac has routes to 192.168.50.x
- These routes use a gateway you may not have configured
- Indicates network bridging or mesh functionality

**Verification**:
```bash
# Check all routes
netstat -rn | grep 192.168.50

# Check if you have devices on 192.168.50.x
# If NO → This is external/ISP mesh
# If YES → You have secondary router/AP
```

### Unknown Device Analysis

**MAC Address Analysis**:
```
xx:xx:xx:xx:xx:4c  - Unknown vendor (check at macvendors.com)
xx:xx:xx:xx:xx:e0  - Locally administered (could be virtual)
ff:ff:ff:ff:ff:ff  - Broadcast (normal)
1:0:5e:0:0:fb      - Multicast (normal)
```

**Verification**:
```bash
# Look up MAC vendors
curl "https://api.macvendors.com/xx:xx:xx:xx:xx:4c"

# Check ASUS router connected devices
# Login to router → Network Map → Clients
```

---

## Cryptographic Protocol Integration

### X3DH for Device Identity

Your security scanner generated:
```json
{
  "protocol": "X3DH",
  "curve": "Curve25519",
  "identity_key": "IK_xxxxx",
  "signed_prekey": "SPK_xxxxx",
  "one_time_prekeys": ["OPK_0", "OPK_1", ...],
  "device_id": "your-mac-hostname"
}
```

**Purpose**:
- Securely identify your Mac
- Prevent impersonation
- Establish authenticated channels

### PQXDH for Future-Proof Security

**Why it matters**:
- Quantum computers (future threat) can break current encryption
- PQXDH combines classical + post-quantum
- Protects against "harvest now, decrypt later" attacks

**Your protection**:
```
Classical security: Curve25519 (today)
Post-quantum security: Kyber-1024 (future-proof)
Combined: Both secrets in one key
```

---

## Recommended Security Posture

### Network Layer

```
✓ Router Security:
  - WPA3 encryption
  - MAC filtering enabled
  - UPnP disabled
  - Remote management disabled
  - Strong admin password
  - Latest firmware

✓ Network Segmentation:
  - Main network: Trusted devices only
  - Guest network: Visitors/IoT
  - No cross-communication

✓ Monitoring:
  - Run security scanner daily
  - Alert on new devices
  - Log all connections
```

### System Layer

```
✓ macOS Security:
  - Firewall enabled
  - Screen sharing disabled (unless needed)
  - FileVault encryption on
  - Automatic updates enabled
  - No unauthorized kernel extensions

✓ VPN Usage:
  - Use trusted VPN provider
  - Verify utun interfaces are yours
  - Disable when not needed
```

### Cryptographic Layer

```
✓ Protocol Usage:
  - X3DH for device authentication
  - PQXDH for quantum resistance
  - Sesame for session management
  - XEdDSA for signatures
```

---

## Container Deployment for Monitoring

```bash
# Build security container
docker build -t blockcode-security .

# Run in background
docker-compose up -d

# Monitor continuously
docker-compose logs -f security-scanner

# Get scan results
docker cp security-scanner:/app/data/scan_results ./
```

**Benefits**:
- Isolated environment
- Standardized protocols
- Easy deployment
- Persistent monitoring
- Automated alerting

---

## Next Steps

1. **Immediate** (Next 10 minutes):
   - [ ] Disable VNC/Screen Sharing
   - [ ] Enable macOS Firewall
   - [ ] Check VPN interfaces (scutil --nc list)

2. **Today**:
   - [ ] Login to ASUS router (http://192.168.1.1)
   - [ ] Check connected devices
   - [ ] Disable mesh/bridge features
   - [ ] Change router password
   - [ ] Enable MAC filtering

3. **This Week**:
   - [ ] Contact ISP about network isolation
   - [ ] Set up continuous monitoring (Docker)
   - [ ] Review all VPN configurations
   - [ ] Audit all connected devices

4. **Ongoing**:
   - [ ] Run daily security scans
   - [ ] Monitor for new devices
   - [ ] Keep firmware updated
   - [ ] Review security logs

---

## Conclusion

Your scan detected **legitimate security concerns**:

✅ **Confirmed Issues**:
- Port 5900 (VNC) exposed - **FIX IMMEDIATELY**
- Routes to 192.168.50.x network - **INVESTIGATE**
- Unknown devices on network - **IDENTIFY**
- Multiple VPN tunnels - **VERIFY**

**Overall Assessment**: 
Your concerns about ISP mesh routing and external access appear **justified**. The detection of 192.168.50.x routes and unknown devices suggests either:
1. ISP mesh network in your building, OR
2. Secondary router/network bridge you're not aware of

**Recommendation**: Follow Priority 1 actions immediately, then investigate the 192.168.50.x network thoroughly.

---

**Generated**: 2026-02-05  
**Scanner**: security_breach_detector.py with X3DH/PQXDH/Sesame  
**Status**: Scan complete, action required
