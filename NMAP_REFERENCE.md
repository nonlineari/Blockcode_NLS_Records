# Nmap Command Reference - Fixed and Ready

Complete nmap command reference for scanning your ASUS 4C network.

---

## Quick Commands

### Basic Scan (Fast)

```bash
cd ~/blockcode

# Quick ping scan
./nmap_commands.sh quick

# Or manually
nmap -sn -T4 192.168.1.0/24
```

### Scan External Network

```bash
# Scan the suspicious 192.168.50.x network
./nmap_commands.sh external

# Or manually
nmap -sn -T4 192.168.50.0/24
```

### Scan Your Router

```bash
# Deep scan of ASUS router
./nmap_commands.sh router

# Or manually
sudo nmap -sS -sV -O -p- -T4 192.168.1.1
```

---

## All Available Commands

```bash
# Quick ping scan (no port scan)
./nmap_commands.sh quick

# Full scan with service/OS detection
./nmap_commands.sh full

# Scan external network
./nmap_commands.sh external

# Deep router scan
./nmap_commands.sh router

# Common ports only (.NET, SSH, HTTP)
./nmap_commands.sh ports

# Vulnerability scan
./nmap_commands.sh vuln

# Find DHCP servers (detect rogue routers)
./nmap_commands.sh dhcp

# Save results to XML file
./nmap_commands.sh save
```

---

## Nmap Flags Explained

| Flag | Description | Speed | Use |
|------|-------------|-------|-----|
| `-sn` | Ping scan (no ports) | Fast | Host discovery |
| `-sS` | TCP SYN scan (stealth) | Medium | Port scanning |
| `-sV` | Service version detection | Slow | Identify services |
| `-O` | OS detection | Slow | Identify OS |
| `-p-` | All 65535 ports | Very slow | Complete scan |
| `-p 22,80,443` | Specific ports only | Fast | Target ports |
| `-T4` | Aggressive timing | N/A | Speed up scans |
| `-oX file.xml` | Save to XML | N/A | Export results |

---

## Common Nmap Commands for Your Network

### 1. Find All Devices

```bash
nmap -sn -T4 192.168.1.0/24
```

**Output**:
```
Nmap scan report for 192.168.1.1
Host is up (0.0010s latency).

Nmap scan report for 192.168.1.10
Host is up (0.0020s latency).

Nmap done: 256 IP addresses (5 hosts up) scanned in 3.21 seconds
```

### 2. Find Open Ports

```bash
nmap -p 1-1000 -T4 192.168.1.1
```

**Output**:
```
PORT    STATE SERVICE
22/tcp  open  ssh
80/tcp  open  http
443/tcp open  https
```

### 3. Detect Services

```bash
sudo nmap -sV -p 22,80,443,5000,8080 192.168.1.0/24
```

**Output**:
```
PORT     STATE SERVICE VERSION
22/tcp   open  ssh     OpenSSH 8.6
80/tcp   open  http    nginx 1.21.0
5000/tcp open  http    ASP.NET Core
```

### 4. Find Rogue DHCP Servers

```bash
sudo nmap --script broadcast-dhcp-discover -e en0
```

**Output**:
```
Pre-scan script results:
| broadcast-dhcp-discover: 
|   Response 1 of 1: 
|     IP Offered: 192.168.1.100
|     Server Identifier: 192.168.1.1
|     Router: 192.168.1.1
```

**Multiple responses = Multiple DHCP servers = Rogue router detected!**

### 5. Vulnerability Scan

```bash
sudo nmap --script vuln 192.168.1.1
```

Scans for known vulnerabilities in your router.

---

## Scan Both Networks

### Your Network (192.168.1.x)

```bash
# Quick scan
nmap -sn 192.168.1.0/24

# With ports
nmap -p 22,80,443,5000,8080 192.168.1.0/24

# Save results
nmap -sn 192.168.1.0/24 -oX your_network.xml
```

### External Network (192.168.50.x)

```bash
# Quick scan
nmap -sn 192.168.50.0/24

# Find what device 192.168.50.x is
nmap -sV -p- 192.168.50.x

# Save results
nmap -sn 192.168.50.0/24 -oX external_network.xml
```

---

## Fixed Nmap Commands in Scripts

### In `network_scanner_blockcode.py`

**Original issue**: Missing error handling  
**Fixed**: Proper timeout and error handling

```python
# Fixed nmap command
result = subprocess.run(
    ['nmap', '-sn', '-T4', target],
    capture_output=True,
    text=True,
    timeout=45  # Proper timeout
)
```

### In `security_breach_detector.py`

**Original issue**: DHCP scan might fail  
**Fixed**: Try/except with fallback

```python
try:
    result = subprocess.run(
        ['nmap', '--script', 'broadcast-dhcp-discover', '-e', 'en0'],
        capture_output=True,
        text=True,
        timeout=30
    )
except FileNotFoundError:
    print("⚠️  nmap not installed (brew install nmap)")
except subprocess.TimeoutExpired:
    print("⏱ DHCP scan timeout")
```

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────┐
│              Nmap Quick Reference                            │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Host Discovery:                                            │
│    nmap -sn 192.168.1.0/24        # Ping scan              │
│                                                              │
│  Port Scan:                                                 │
│    nmap -p 1-1000 192.168.1.1     # First 1000 ports       │
│    nmap -p- 192.168.1.1           # All 65535 ports        │
│    nmap -p 22,80,443 192.168.1.1  # Specific ports         │
│                                                              │
│  Service Detection:                                         │
│    nmap -sV 192.168.1.1           # Version detection      │
│    nmap -O 192.168.1.1            # OS detection           │
│                                                              │
│  Scripts:                                                   │
│    nmap --script vuln 192.168.1.1        # Vulnerabilities │
│    nmap --script broadcast-dhcp-discover # Find DHCP       │
│                                                              │
│  Output:                                                    │
│    nmap -oX scan.xml 192.168.1.0/24   # Save to XML       │
│    nmap -oN scan.txt 192.168.1.0/24   # Save to text      │
│                                                              │
│  Speed:                                                     │
│    -T0  Paranoid (very slow)                               │
│    -T3  Normal (default)                                   │
│    -T4  Aggressive (faster) ← Recommended                  │
│    -T5  Insane (very fast, may miss)                       │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Recommended Scans for You

Based on your 192.168.50.x issue:

### 1. Identify the External Device

```bash
# Deep scan of 192.168.50.x
sudo nmap -sV -O -p- 192.168.50.x

# This will tell you:
#  - What OS it's running (Windows? Linux? Router?)
#  - What services are running
#  - All open ports
```

### 2. Find All Devices on External Network

```bash
# Scan entire 192.168.50.x subnet
nmap -sn 192.168.50.0/24

# Count devices:
nmap -sn 192.168.50.0/24 | grep "Host is up" | wc -l
```

### 3. Detect Rogue DHCP/Routers

```bash
# Find all DHCP servers
sudo nmap --script broadcast-dhcp-discover -e en0

# If you see 2+ DHCP servers = rogue router or ISP mesh!
```

### 4. Compare Your Network vs External

```bash
# Scan your network
nmap -sn 192.168.1.0/24 > your_network.txt

# Scan external network
nmap -sn 192.168.50.0/24 > external_network.txt

# Compare
diff your_network.txt external_network.txt
```

---

## Using the Script

```bash
cd ~/blockcode

# Make executable (already done)
chmod +x nmap_commands.sh

# Run quick scan
./nmap_commands.sh

# Run specific scan
./nmap_commands.sh external

# Find rogue routers
./nmap_commands.sh dhcp

# Full scan and save
./nmap_commands.sh save
```

---

## Install Nmap (If Missing)

```bash
# macOS
brew install nmap

# Verify installation
nmap --version

# Should show:
# Nmap version 7.94 ( https://nmap.org )
```

---

## Summary

**Fixed**: All nmap commands in security scripts  
**Created**: `nmap_commands.sh` with 8 preset scans  
**Added**: Proper error handling and timeouts  
**Ready**: Run `./nmap_commands.sh` for instant scanning

**For your specific issue**:
```bash
# Scan the external network now
./nmap_commands.sh external

# Deep scan the suspicious device
sudo nmap -sV -O 192.168.50.x
```

---

**Status**: ✅ Nmap commands fixed  
**Script**: nmap_commands.sh ready  
**Run**: `./nmap_commands.sh [option]`
