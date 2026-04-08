#!/bin/bash
#
# Nmap Commands for ASUS 4C Network Scanning
# Proper nmap commands for network security analysis
#
# Usage: ./nmap_commands.sh [option]
#

# Configuration
ASUS_SUBNET="192.168.1.0/24"
EXTERNAL_SUBNET="192.168.50.0/24"
ROUTER_IP="192.168.1.1"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "================================================================================"
echo "Nmap Network Scanner - ASUS 4C"
echo "================================================================================"
echo ""

# Check if nmap is installed
if ! command -v nmap &> /dev/null; then
    echo "❌ nmap is not installed"
    echo "   Install with: brew install nmap"
    exit 1
fi

echo "✓ nmap version: $(nmap --version | head -1)"
echo ""

# Parse command
case "$1" in
    "quick"|"")
        echo "🔍 Quick ping scan of your network ($ASUS_SUBNET)..."
        echo "   Command: nmap -sn -T4 $ASUS_SUBNET"
        echo ""
        nmap -sn -T4 $ASUS_SUBNET
        ;;
    
    "full")
        echo "🔍 Full scan of your network ($ASUS_SUBNET)..."
        echo "   Command: nmap -sS -sV -O -T4 $ASUS_SUBNET"
        echo "   (This may take several minutes)"
        echo ""
        sudo nmap -sS -sV -O -T4 $ASUS_SUBNET
        ;;
    
    "external")
        echo "🔍 Scanning external network ($EXTERNAL_SUBNET)..."
        echo "   Command: nmap -sn -T4 $EXTERNAL_SUBNET"
        echo ""
        nmap -sn -T4 $EXTERNAL_SUBNET
        ;;
    
    "router")
        echo "🔍 Deep scan of ASUS router ($ROUTER_IP)..."
        echo "   Command: nmap -sS -sV -O -p- -T4 $ROUTER_IP"
        echo ""
        sudo nmap -sS -sV -O -p- -T4 $ROUTER_IP
        ;;
    
    "ports")
        echo "🔍 Common port scan ($ASUS_SUBNET)..."
        echo "   Ports: 22(SSH), 80(HTTP), 443(HTTPS), 5000(.NET), 8080(.NET)"
        echo ""
        nmap -p 22,80,443,5000,5001,8080,8081 -T4 $ASUS_SUBNET
        ;;
    
    "vuln")
        echo "🔍 Vulnerability scan ($ASUS_SUBNET)..."
        echo "   Command: nmap --script vuln $ASUS_SUBNET"
        echo ""
        sudo nmap --script vuln $ASUS_SUBNET
        ;;
    
    "dhcp")
        echo "🔍 DHCP server detection..."
        echo "   Command: nmap --script broadcast-dhcp-discover -e en0"
        echo ""
        sudo nmap --script broadcast-dhcp-discover -e en0
        ;;
    
    "save")
        TIMESTAMP=$(date +%Y%m%d_%H%M%S)
        OUTPUT="nmap_scan_${TIMESTAMP}.xml"
        echo "🔍 Full scan with save to file..."
        echo "   Output: $OUTPUT"
        echo ""
        sudo nmap -sS -sV -O -T4 -oX "$OUTPUT" $ASUS_SUBNET
        echo ""
        echo "✓ Scan saved to: $OUTPUT"
        echo "   View with: cat $OUTPUT"
        ;;
    
    *)
        echo "Usage: ./nmap_commands.sh [option]"
        echo ""
        echo "Options:"
        echo "  quick      - Quick ping scan of your network (default)"
        echo "  full       - Full service/OS detection scan"
        echo "  external   - Scan external network (192.168.50.x)"
        echo "  router     - Deep scan of ASUS router"
        echo "  ports      - Scan common ports (.NET, SSH, HTTP)"
        echo "  vuln       - Vulnerability scanning"
        echo "  dhcp       - Detect DHCP servers (find rogue routers)"
        echo "  save       - Full scan and save to XML file"
        echo ""
        echo "Examples:"
        echo "  ./nmap_commands.sh              # Quick scan"
        echo "  ./nmap_commands.sh full         # Full scan (slow)"
        echo "  ./nmap_commands.sh external     # Scan 192.168.50.x"
        echo "  ./nmap_commands.sh dhcp         # Find rogue DHCP servers"
        echo "  ./nmap_commands.sh save         # Save results to file"
        echo ""
        echo "Nmap flags explained:"
        echo "  -sn    Ping scan (no port scan)"
        echo "  -sS    TCP SYN scan (stealth scan)"
        echo "  -sV    Version detection"
        echo "  -O     OS detection"
        echo "  -p-    Scan all 65535 ports"
        echo "  -T4    Aggressive timing (faster)"
        echo "  -oX    Output to XML file"
        echo ""
        exit 0
        ;;
esac

echo ""
echo "================================================================================"
