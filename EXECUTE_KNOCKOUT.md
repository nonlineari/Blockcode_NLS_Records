# Execute Protocol Knockout - Manual Steps

Since automated sudo commands require interactive password input, here are the manual steps to execute the protocol knockout.

---

## Option 1: Run Shell Script (Easiest)

```bash
cd ~/blockcode

# Run the knockout script (will prompt for password)
sudo ./knockout_protocols.sh
```

This script will:
- Enable macOS firewall (pf)
- Block entire 192.168.50.0/24 subnet
- Block SSH (port 22)
- Block .NET protocols (ports 5000, 5001, 8080, 8081, 50051)
- Show active rules

---

## Option 2: Manual Commands

Copy and paste these commands one by one:

```bash
# 1. Enable pf firewall
sudo pfctl -e

# 2. Block external network (192.168.50.x)
echo "block drop from 192.168.50.0/24 to any" | sudo pfctl -a blockcode -f -
echo "block drop from any to 192.168.50.0/24" | sudo pfctl -a blockcode -f -

# 3. Block SSH from external
echo "block drop from 192.168.50.0/24 to any port 22" | sudo pfctl -a blockcode -f -

# 4. Block .NET protocols
echo "block drop from any to any port 5000" | sudo pfctl -a blockcode -f -
echo "block drop from any to any port 5001" | sudo pfctl -a blockcode -f -
echo "block drop from any to any port 8080" | sudo pfctl -a blockcode -f -
echo "block drop from any to any port 8081" | sudo pfctl -a blockcode -f -
echo "block drop from any to any port 50051" | sudo pfctl -a blockcode -f -

# 5. Verify rules are active
sudo pfctl -s rules -a blockcode
```

---

## Option 3: Conservative Blocking (Recommended)

If you want to block ONLY the external network and keep SSH/.NET working for your own use:

```bash
# Enable pf
sudo pfctl -e

# Block ONLY 192.168.50.x subnet
cat << 'EOF' | sudo pfctl -a blockcode -f -
block drop from 192.168.50.0/24 to any
block drop from any to 192.168.50.0/24
EOF

# Verify
sudo pfctl -s rules -a blockcode
```

This blocks the external routing but keeps your SSH and .NET services working.

---

## Verify It's Working

After applying rules:

```bash
# 1. Check firewall rules
sudo pfctl -s rules -a blockcode

# Expected output:
# block drop from 192.168.50.0/24 to any
# block drop from any to 192.168.50.0/24
# block drop from any to any port 22
# block drop from any to any port 5000
# ... etc

# 2. Test that external network is blocked
ping 192.168.50.x
# Should timeout (blocked)

# 3. Scan again to verify
cd ~/blockcode
source venv/bin/activate
python3 protocol_knockout_manager.py --scan

# Should show 0 connections from 192.168.50.x
```

---

## To Undo (Remove Blocks)

If you need to remove all blocks:

```bash
# Remove all rules from blockcode anchor
sudo pfctl -a blockcode -F all

# Verify they're gone
sudo pfctl -s rules -a blockcode
# Should show no rules

# Optionally disable pf entirely (not recommended)
# sudo pfctl -d
```

---

## What Will Happen

### When You Run the Script

1. **Password prompt**: You'll need to enter your macOS password
2. **pf enabled**: Firewall will be activated
3. **Rules applied**: All blocking rules added to "blockcode" anchor
4. **Verification**: Script shows active rules

### After Blocking

**Stopped**:
- ❌ Traffic from 192.168.50.x can't route through you
- ❌ SSH connections (port 22) blocked
- ❌ .NET applications on blocked ports won't connect

**Still Working**:
- ✅ Your internet browsing (HTTP/HTTPS on port 80/443 not blocked)
- ✅ Most applications (only specific ports blocked)
- ✅ Your local network (192.168.1.x)

**May Break**:
- ⚠️  Your own SSH to servers (if you use it)
- ⚠️  Git over SSH (use HTTPS instead: `git remote set-url origin https://...`)
- ⚠️  .NET development tools (if you use them)

---

## Recommended: Conservative Approach

**Best option for most users**:

```bash
cd ~/blockcode

# Run the script
sudo ./knockout_protocols.sh
```

Then **monitor** to see if the external routing stops:

```bash
# Wait a few minutes, then scan again
source venv/bin/activate
python3 protocol_knockout_manager.py --scan

# Check if 192.168.50.x traffic is gone
# If yes = blocking worked!
# If no = may need additional rules
```

---

**Ready when you are**: Run `sudo ./knockout_protocols.sh` in your terminal.
