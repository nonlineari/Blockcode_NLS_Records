# Selective Knock-In Guide - Local Machine + Router Only

Allow .NET protocols ONLY from your local machine and ASUS router, while blocking external networks.

---

## The Problem

Your scan detected:
- ✅ .NET protocols from **192.168.50.x** (external network)
- ✅ SSH from **192.168.50.x** (external network)
- ❌ You want .NET to work for YOUR machine only

**Solution**: Selective firewall rules

---

## Quick Solution

### Option 1: Shell Script (Recommended)

```bash
cd ~/blockcode

# Run selective knock-in (will prompt for password)
sudo ./selective_knockin.sh
```

### Option 2: Python Manager

```bash
cd ~/blockcode
source venv/bin/activate

# Dry run (preview)
python3 protocol_knockin_manager.py --selective

# Execute (requires sudo password interactively)
sudo python3 protocol_knockin_manager.py --selective --execute
```

---

## What This Does

### Firewall Rules Applied

```
ALLOW .NET protocols from:
  ✓ 127.0.0.1 (your local machine)
  ✓ 192.168.1.1 (your ASUS router)
  ✓ 192.168.1.0/24 (your entire subnet)

BLOCK .NET protocols from:
  ✗ 192.168.50.0/24 (external network)
  ✗ Any other source

BLOCK SSH from:
  ✗ Anything outside 192.168.1.0/24

BLOCK entirely:
  ✗ 192.168.50.0/24 (bidirectional block)
```

### Ports Affected

**.NET ports** (local only):
- 5000 (ASP.NET Core HTTP)
- 5001 (ASP.NET Core HTTPS)
- 8080 (.NET Remoting)
- 8081 (.NET Remoting alt)
- 50051 (gRPC .NET)

**SSH port** (local subnet only):
- 22 (SSH)

---

## Result

**After applying selective knock-in**:

**✅ WORKS (Your traffic)**:
```
Your Mac (192.168.1.10) → .NET service on port 5000 ✓
ASUS Router (192.168.1.1) → .NET service on port 8080 ✓
Your devices (192.168.1.x) → Any .NET port ✓
```

**❌ BLOCKED (External traffic)**:
```
192.168.50.x → .NET service on port 5000 ✗ BLOCKED
192.168.50.x → SSH on port 22 ✗ BLOCKED
192.168.50.x → Anything ✗ BLOCKED
```

---

## Verify It's Working

### Step 1: Apply Rules

```bash
sudo ./selective_knockin.sh
```

### Step 2: Check Firewall

```bash
# View active rules
sudo pfctl -s rules -a blockcode

# Should show:
# block drop from 192.168.50.0/24 to any
# block drop from any to 192.168.50.0/24
# pass in quick proto tcp from 127.0.0.1 to any port 5000
# pass in quick proto tcp from 192.168.1.1 to any port 5000
# pass in quick proto tcp from 192.168.1.0/24 to any port 5000
# block drop from any to any port 5000
# [... same pattern for other ports ...]
```

### Step 3: Test Blocking

```bash
# Wait a few minutes, then scan again
cd ~/blockcode
source venv/bin/activate

python3 protocol_knockout_manager.py --scan

# Should show:
#   .NET protocols: 0 from 192.168.50.x (blocked!)
#   SSH connections: 0 from 192.168.50.x (blocked!)
```

### Step 4: Test Your Services Still Work

```bash
# Test local .NET (if you have any)
curl http://localhost:5000
# Should work ✓

# Test SSH to your own servers
ssh your-server.com
# Should work ✓ (if server is on your subnet or internet, not 192.168.50.x)
```

---

## Rule Logic Explanation

### pf (Packet Filter) Rule Order

Rules are processed in order. `quick` keyword means "stop processing if matched".

```
Rule 1: pass quick from 127.0.0.1 to port 5000
  → If traffic is from localhost, ALLOW immediately

Rule 2: pass quick from 192.168.1.1 to port 5000
  → If traffic is from your router, ALLOW immediately

Rule 3: pass quick from 192.168.1.0/24 to port 5000
  → If traffic is from your subnet, ALLOW immediately

Rule 4: block from any to port 5000
  → Everything else BLOCKED
```

**Result**: Only local machine, router, and your subnet can use .NET ports.

---

## Commands Reference

### Apply Selective Knock-In

```bash
# Shell script (easiest)
sudo ./selective_knockin.sh

# Python manager (alternative)
sudo python3 protocol_knockin_manager.py --selective --execute

# Or shorthand
sudo python3 protocol_knockin_manager.py --local-only --execute
```

### Remove All Rules (Allow Everything)

```bash
# Shell script
sudo ./knockin_protocols.sh

# Python manager
sudo python3 protocol_knockin_manager.py --knockin-all --execute

# Manual
sudo pfctl -a blockcode -F all
```

### View Current Rules

```bash
# Python manager
python3 protocol_knockin_manager.py --show

# Manual
sudo pfctl -s rules -a blockcode
```

---

## Comparison Table

| Mode | External .NET | Local .NET | External SSH | Local SSH | Use Case |
|------|--------------|------------|--------------|-----------|----------|
| **Knockout All** | ✗ Block | ✗ Block | ✗ Block | ✗ Block | Maximum security |
| **Selective** | ✗ Block | ✓ Allow | ✗ Block | ✓ Allow | **RECOMMENDED** |
| **Knockin All** | ✓ Allow | ✓ Allow | ✓ Allow | ✓ Allow | Disable security |

---

## Your Specific Use Case

**What you want**: .NET protocols should work for YOUR machine and router ONLY

**Solution**: Selective knock-in

```bash
# Apply selective rules
sudo ./selective_knockin.sh

# This allows:
#   Your Mac → .NET service ✓
#   ASUS router → .NET service ✓
#   Your phones/laptops (192.168.1.x) → .NET service ✓
#
# This blocks:
#   192.168.50.x → .NET service ✗
#   External networks → .NET service ✗
```

---

## Advanced: Custom Selective Rules

### Allow Specific IP Only

```bash
# Allow .NET ONLY from your Mac's specific IP
cat << 'EOF' | sudo pfctl -a blockcode -f -
# Block external network
block drop from 192.168.50.0/24 to any

# Allow .NET from your specific IP only
pass in quick proto tcp from 192.168.1.10 to any port 5000
pass in quick proto tcp from 192.168.1.10 to any port 5001
pass in quick proto tcp from 192.168.1.10 to any port 8080

# Block all other .NET
block drop from any to any port 5000
block drop from any to any port 5001
block drop from any to any port 8080
EOF
```

### Allow SSH to Specific Servers Only

```bash
# Allow SSH ONLY to your work server
pass out quick proto tcp from any to 203.0.113.10 port 22
block drop from any to any port 22
```

---

## Scripts Available

```bash
# Three scripts created for you:

1. knockout_protocols.sh
   → Blocks everything
   → Use: sudo ./knockout_protocols.sh

2. selective_knockin.sh
   → Blocks external, allows local/router
   → Use: sudo ./selective_knockin.sh ← RECOMMENDED

3. knockin_protocols.sh
   → Removes all blocks
   → Use: sudo ./knockin_protocols.sh
```

---

## Quick Start

```bash
cd ~/blockcode

# Apply selective rules (local + router only)
sudo ./selective_knockin.sh

# Wait 2-3 minutes, then scan again
source venv/bin/activate
python3 protocol_knockout_manager.py --scan

# Should show 0 connections from 192.168.50.x!
```

---

## Troubleshooting

### "Operation not permitted"
```bash
# Make sure script is executable
chmod +x selective_knockin.sh

# Run with sudo
sudo ./selective_knockin.sh
```

### "pf not enabled"
```bash
# Enable pf first
sudo pfctl -e

# Then run script
sudo ./selective_knockin.sh
```

### "Rules not taking effect"
```bash
# Flush all rules first
sudo pfctl -a blockcode -F all

# Then apply selective
sudo ./selective_knockin.sh

# Verify
sudo pfctl -s rules -a blockcode
```

### "My .NET app still doesn't work"
```bash
# Check if your app is using different port
netstat -an | grep LISTEN | grep your_app_name

# If it's on different port, add to selective_knockin.sh:
# pass in quick proto tcp from 127.0.0.1 to any port XXXX
```

---

## Conclusion

**Selective knock-in** is the best solution for your case:

✅ **Allows** .NET protocols for your local machine and ASUS router  
✅ **Blocks** .NET protocols from external network (192.168.50.x)  
✅ **Blocks** SSH from external  
✅ **Maintains** security while keeping your services working  

**Run now**: `sudo ./selective_knockin.sh`

---

**Created**: 2026-02-05  
**Mode**: Selective local-only knock-in  
**Files**: selective_knockin.sh, protocol_knockin_manager.py  
**Status**: Ready to execute
