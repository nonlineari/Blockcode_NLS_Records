#!/bin/bash
#
# Selective Protocol Knock-In
# Allow .NET protocols ONLY from local machine and your ASUS router
# Block everything else
#
# Usage: sudo ./selective_knockin.sh
#

set -e

echo "================================================================================"
echo "Selective Protocol Knock-In - Local Only"
echo "================================================================================"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "❌ This script must be run with sudo"
    echo "   Run: sudo ./selective_knockin.sh"
    exit 1
fi

# Configuration
LOCAL_IP="127.0.0.1"
ROUTER_IP="192.168.1.1"
YOUR_SUBNET="192.168.1.0/24"
EXTERNAL_SUBNET="192.168.50.0/24"

echo "✓ Running with sudo privileges"
echo ""
echo "Configuration:"
echo "  Local IP: $LOCAL_IP"
echo "  Router IP: $ROUTER_IP"
echo "  Your subnet: $YOUR_SUBNET"
echo "  External subnet (BLOCK): $EXTERNAL_SUBNET"
echo ""

# Enable pf firewall
echo "🔥 Enabling macOS packet filter (pf)..."
pfctl -e 2>/dev/null || echo "   (pf already enabled)"
echo ""

# Create selective rules
echo "🔓 Creating selective firewall rules..."
cat << EOF | pfctl -a blockcode -f -
# BLOCK external network entirely
block drop from $EXTERNAL_SUBNET to any
block drop from any to $EXTERNAL_SUBNET

# BLOCK SSH from external
block drop from !$YOUR_SUBNET to any port 22

# .NET Protocols: ALLOW from local and router, BLOCK from external
# Port 5000 (ASP.NET Core HTTP)
pass in quick proto tcp from $LOCAL_IP to any port 5000
pass in quick proto tcp from $ROUTER_IP to any port 5000
pass in quick proto tcp from $YOUR_SUBNET to any port 5000
block drop from any to any port 5000

# Port 5001 (ASP.NET Core HTTPS)
pass in quick proto tcp from $LOCAL_IP to any port 5001
pass in quick proto tcp from $ROUTER_IP to any port 5001
pass in quick proto tcp from $YOUR_SUBNET to any port 5001
block drop from any to any port 5001

# Port 8080 (.NET Remoting)
pass in quick proto tcp from $LOCAL_IP to any port 8080
pass in quick proto tcp from $ROUTER_IP to any port 8080
pass in quick proto tcp from $YOUR_SUBNET to any port 8080
block drop from any to any port 8080

# Port 8081 (.NET Remoting alt)
pass in quick proto tcp from $LOCAL_IP to any port 8081
pass in quick proto tcp from $ROUTER_IP to any port 8081
pass in quick proto tcp from $YOUR_SUBNET to any port 8081
block drop from any to any port 8081

# Port 50051 (gRPC)
pass in quick proto tcp from $LOCAL_IP to any port 50051
pass in quick proto tcp from $ROUTER_IP to any port 50051
pass in quick proto tcp from $YOUR_SUBNET to any port 50051
block drop from any to any port 50051
EOF

echo "   ✓ Selective firewall rules applied"
echo ""

# Show active rules
echo "📋 Active firewall rules:"
echo "--------------------------------------------------------------------------------"
pfctl -s rules -a blockcode
echo "--------------------------------------------------------------------------------"
echo ""

echo "✅ Selective knock-in complete!"
echo ""
echo "Policy:"
echo "  ✓ ALLOW .NET protocols from:"
echo "     - Local machine (127.0.0.1)"
echo "     - ASUS router (192.168.1.1)"
echo "     - Your subnet (192.168.1.0/24)"
echo ""
echo "  ✗ BLOCK .NET protocols from:"
echo "     - External network (192.168.50.0/24)"
echo "     - Unknown sources"
echo ""
echo "  ✗ BLOCK SSH from:"
echo "     - External networks (not 192.168.1.x)"
echo ""
echo "To remove all rules:"
echo "  sudo pfctl -a blockcode -F all"
echo ""
echo "================================================================================"
