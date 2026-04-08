#!/bin/bash
#
# Protocol Knockout Script
# Blocks external network (192.168.50.x), SSH, and .NET protocols
#
# Usage: sudo ./knockout_protocols.sh
#

set -e

echo "================================================================================"
echo "Protocol Knockout - Executing Firewall Rules"
echo "================================================================================"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "❌ This script must be run with sudo"
    echo "   Run: sudo ./knockout_protocols.sh"
    exit 1
fi

echo "✓ Running with sudo privileges"
echo ""

# Enable pf firewall
echo "🔥 Enabling macOS packet filter (pf)..."
pfctl -e 2>/dev/null || echo "   (pf already enabled)"
echo ""

# Create anchor if not exists
echo "📌 Setting up 'blockcode' firewall anchor..."
echo ""

# Block external network (192.168.50.x)
echo "🔨 Blocking external subnet 192.168.50.0/24..."
cat << 'EOF' | pfctl -a blockcode -f -
# Block entire external network
block drop from 192.168.50.0/24 to any
block drop from any to 192.168.50.0/24

# Block SSH (port 22)
block drop from any to any port 22

# Block .NET protocols
block drop from any to any port 5000
block drop from any to any port 5001
block drop from any to any port 8080
block drop from any to any port 8081
block drop from any to any port 50051
EOF

echo "   ✓ Firewall rules applied"
echo ""

# Show active rules
echo "📋 Active firewall rules in 'blockcode' anchor:"
echo "--------------------------------------------------------------------------------"
pfctl -s rules -a blockcode
echo "--------------------------------------------------------------------------------"
echo ""

echo "✅ Protocol knockout complete!"
echo ""
echo "Blocked:"
echo "  • External network: 192.168.50.0/24"
echo "  • SSH: port 22"
echo "  • .NET: ports 5000, 5001, 8080, 8081, 50051"
echo ""
echo "To remove these blocks, run:"
echo "  sudo pfctl -a blockcode -F all"
echo ""
echo "================================================================================"
