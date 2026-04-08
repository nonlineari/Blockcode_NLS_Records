#!/bin/bash
#
# Protocol Knock-In Script
# Removes firewall blocks and allows protocols
#
# Usage: sudo ./knockin_protocols.sh
#

set -e

echo "================================================================================"
echo "Protocol Knock-In - Removing Firewall Blocks"
echo "================================================================================"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "❌ This script must be run with sudo"
    echo "   Run: sudo ./knockin_protocols.sh"
    exit 1
fi

echo "✓ Running with sudo privileges"
echo ""

# Show current blocks
echo "📋 Current firewall rules (before removal):"
echo "--------------------------------------------------------------------------------"
pfctl -s rules -a blockcode 2>/dev/null || echo "No rules in blockcode anchor"
echo "--------------------------------------------------------------------------------"
echo ""

# Remove all blocks from blockcode anchor
echo "🔓 Removing all firewall blocks from 'blockcode' anchor..."
pfctl -a blockcode -F all 2>/dev/null

echo "   ✓ All blocks removed"
echo ""

# Verify removal
echo "📋 Firewall rules after removal:"
echo "--------------------------------------------------------------------------------"
pfctl -s rules -a blockcode 2>/dev/null || echo "No rules (all protocols allowed)"
echo "--------------------------------------------------------------------------------"
echo ""

echo "✅ Protocol knock-in complete!"
echo ""
echo "Allowed (blocks removed):"
echo "  • External network: 192.168.50.0/24 (if was blocked)"
echo "  • SSH: port 22 (if was blocked)"
echo "  • .NET: ports 5000, 5001, 8080, 8081, 50051 (if were blocked)"
echo ""
echo "To block again, run:"
echo "  sudo ./knockout_protocols.sh"
echo ""
echo "To show current firewall state:"
echo "  sudo pfctl -s rules -a blockcode"
echo ""
echo "================================================================================"
