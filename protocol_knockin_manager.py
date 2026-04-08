"""Protocol Knock-In Manager - Reactivate and allow protocols.

Reverses knockout by:
1. Removing firewall blocks
2. Allowing .NET protocols
3. Allowing SSH connections
4. Restoring blocked files
5. Auto-allowing protocols when detected
"""

import subprocess
import json
import shutil
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path


class ProtocolKnockinManager:
    """Manage protocol knock-in (reactivation/allowing)."""
    
    def __init__(self, network_name: str = "asus 4c"):
        """
        Initialize protocol knock-in manager.
        
        Args:
            network_name: Target network name
        """
        self.network_name = network_name
        self.allowed_protocols = set()
        self.allowed_ports = set()
        self.restored_files = []
        self.active_allowances = []
        
        print(f"🔓 Protocol Knock-In Manager initialized")
        print(f"   Network: {network_name}")
        print(f"   Mode: ALLOW/REACTIVATE protocols")
    
    def knockin_all_protocols(self, execute: bool = True) -> Dict[str, Any]:
        """
        Knock-in (allow) all protocols by removing firewall blocks.
        
        Args:
            execute: If False, dry run only
            
        Returns:
            Result dictionary
        """
        print("\n🔓 Knocking in ALL protocols...")
        print("   Action: Remove all firewall blocks")
        
        if not execute:
            print("\n   [DRY RUN] Would execute:")
            print("      sudo pfctl -a blockcode -F all")
            print("      sudo pfctl -d  (optional - disable pf)")
            
            return {
                "status": "dry_run",
                "action": "knockin_all",
                "executed": False
            }
        
        try:
            # Remove all rules from blockcode anchor
            result = subprocess.run(
                ['sudo', 'pfctl', '-a', 'blockcode', '-F', 'all'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                print("   ✓ All firewall blocks removed")
                print("   ✓ Protocols reactivated")
                
                # Record allowed protocols
                self.allowed_protocols = {'SSH', '.NET', 'All'}
                self.allowed_ports = {22, 5000, 5001, 8080, 8081, 50051}
                
                return {
                    "status": "success",
                    "action": "knockin_all",
                    "executed": True,
                    "protocols_allowed": list(self.allowed_protocols),
                    "ports_allowed": list(self.allowed_ports),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                print(f"   ✗ Failed to remove blocks: {result.stderr}")
                return {
                    "status": "failed",
                    "error": result.stderr,
                    "executed": True
                }
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
            return {
                "status": "error",
                "error": str(e),
                "executed": False
            }
    
    def knockin_ssh_protocol(self, execute: bool = True) -> Dict[str, Any]:
        """
        Knock-in (allow) SSH protocol.
        
        Args:
            execute: If False, dry run only
            
        Returns:
            Result dictionary
        """
        print("\n🔓 Knocking in SSH protocol...")
        
        if not execute:
            print("   [DRY RUN] Would remove SSH block from firewall")
            return {"status": "dry_run", "protocol": "SSH"}
        
        try:
            # Get current rules, remove SSH blocks, re-apply
            result = subprocess.run(
                ['sudo', 'pfctl', '-s', 'rules', '-a', 'blockcode'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                # Filter out SSH blocking rules
                current_rules = result.stdout.split('\n')
                new_rules = [r for r in current_rules if 'port 22' not in r and r.strip()]
                
                # Flush and re-apply without SSH block
                subprocess.run(['sudo', 'pfctl', '-a', 'blockcode', '-F', 'rules'],
                             capture_output=True, timeout=5)
                
                if new_rules:
                    rules_text = '\n'.join(new_rules).encode()
                    subprocess.run(['sudo', 'pfctl', '-a', 'blockcode', '-f', '-'],
                                 input=rules_text, capture_output=True, timeout=5)
                
                print("   ✓ SSH protocol allowed (block removed)")
                self.allowed_protocols.add('SSH')
                self.allowed_ports.add(22)
                
                return {
                    "status": "success",
                    "protocol": "SSH",
                    "port": 22,
                    "executed": True
                }
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
            return {"status": "error", "error": str(e)}
    
    def knockin_dotnet_protocols(self, execute: bool = True) -> Dict[str, Any]:
        """
        Knock-in (allow) .NET protocols.
        
        Args:
            execute: If False, dry run only
            
        Returns:
            Result dictionary
        """
        print("\n🔓 Knocking in .NET protocols...")
        
        dotnet_ports = [5000, 5001, 8080, 8081, 50051]
        
        if not execute:
            print("   [DRY RUN] Would remove .NET blocks from firewall")
            print(f"   Ports: {', '.join(map(str, dotnet_ports))}")
            return {"status": "dry_run", "protocol": ".NET"}
        
        try:
            # Get current rules
            result = subprocess.run(
                ['sudo', 'pfctl', '-s', 'rules', '-a', 'blockcode'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                # Filter out .NET port blocks
                current_rules = result.stdout.split('\n')
                new_rules = []
                
                for rule in current_rules:
                    if rule.strip():
                        # Skip rules that block .NET ports
                        skip = False
                        for port in dotnet_ports:
                            if f'port {port}' in rule:
                                skip = True
                                break
                        
                        if not skip:
                            new_rules.append(rule)
                
                # Flush and re-apply
                subprocess.run(['sudo', 'pfctl', '-a', 'blockcode', '-F', 'rules'],
                             capture_output=True, timeout=5)
                
                if new_rules:
                    rules_text = '\n'.join(new_rules).encode()
                    subprocess.run(['sudo', 'pfctl', '-a', 'blockcode', '-f', '-'],
                                 input=rules_text, capture_output=True, timeout=5)
                
                print("   ✓ .NET protocols allowed (blocks removed)")
                print(f"   ✓ Ports: {', '.join(map(str, dotnet_ports))}")
                
                self.allowed_protocols.add('.NET')
                self.allowed_ports.update(dotnet_ports)
                
                return {
                    "status": "success",
                    "protocol": ".NET",
                    "ports": dotnet_ports,
                    "executed": True
                }
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
            return {"status": "error", "error": str(e)}
    
    def knockin_external_network(self, 
                                subnet: str = "192.168.50.0/24",
                                execute: bool = True) -> Dict[str, Any]:
        """
        Knock-in (allow) external network subnet.
        
        Args:
            subnet: Subnet to allow (e.g., 192.168.50.0/24)
            execute: If False, dry run only
            
        Returns:
            Result dictionary
        """
        print(f"\n🔓 Knocking in external network: {subnet}")
        
        if not execute:
            print(f"   [DRY RUN] Would remove block for {subnet}")
            return {"status": "dry_run", "subnet": subnet}
        
        try:
            # Get current rules
            result = subprocess.run(
                ['sudo', 'pfctl', '-s', 'rules', '-a', 'blockcode'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                # Filter out rules blocking this subnet
                current_rules = result.stdout.split('\n')
                new_rules = [r for r in current_rules 
                            if subnet.split('/')[0] not in r and r.strip()]
                
                # Flush and re-apply
                subprocess.run(['sudo', 'pfctl', '-a', 'blockcode', '-F', 'rules'],
                             capture_output=True, timeout=5)
                
                if new_rules:
                    rules_text = '\n'.join(new_rules).encode()
                    subprocess.run(['sudo', 'pfctl', '-a', 'blockcode', '-f', '-'],
                                 input=rules_text, capture_output=True, timeout=5)
                
                print(f"   ✓ Network {subnet} allowed (blocks removed)")
                
                return {
                    "status": "success",
                    "subnet": subnet,
                    "executed": True
                }
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
            return {"status": "error", "error": str(e)}
    
    def restore_quarantined_files(self,
                                  quarantine_dir: str = None,
                                  restore_to: str = None,
                                  execute: bool = True) -> Dict[str, Any]:
        """
        Restore files from quarantine.
        
        Args:
            quarantine_dir: Quarantine directory
            restore_to: Directory to restore to (default: original Downloads)
            execute: If False, dry run only
            
        Returns:
            Restore result
        """
        if quarantine_dir is None:
            quarantine_dir = str(Path.home() / "quarantine_blocked_files")
        
        if restore_to is None:
            restore_to = str(Path.home() / "Downloads")
        
        print(f"\n🔓 Restoring quarantined files...")
        print(f"   From: {quarantine_dir}")
        print(f"   To: {restore_to}")
        
        quarantine_path = Path(quarantine_dir)
        
        if not quarantine_path.exists():
            print("   ℹ️  No quarantine directory found")
            return {"status": "no_quarantine", "executed": False}
        
        files = list(quarantine_path.glob("*"))
        
        if not files:
            print("   ℹ️  No files in quarantine")
            return {"status": "empty_quarantine", "executed": False}
        
        if not execute:
            print(f"\n   [DRY RUN] Would restore {len(files)} files:")
            for f in files[:5]:
                print(f"      → {f.name}")
            
            return {
                "status": "dry_run",
                "file_count": len(files),
                "executed": False
            }
        
        try:
            restore_path = Path(restore_to)
            restore_path.mkdir(parents=True, exist_ok=True)
            
            restored = []
            for file in files:
                dest = restore_path / file.name
                shutil.move(str(file), str(dest))
                restored.append(str(file))
            
            print(f"   ✓ Restored {len(restored)} files to {restore_to}")
            self.restored_files = restored
            
            return {
                "status": "success",
                "restored": len(restored),
                "files": restored,
                "location": restore_to,
                "executed": True
            }
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
            return {"status": "error", "error": str(e)}
    
    def auto_knockin_on_detection(self,
                                 scan_interval: int = 30,
                                 protocols_to_allow: List[str] = None):
        """
        Automatically knock-in (allow) protocols when detected.
        
        This is the REVERSE of auto-block:
        - When .NET traffic is detected → ALLOW it
        - When SSH connections appear → ALLOW them
        - When blocked files appear → RESTORE access
        
        Args:
            scan_interval: Seconds between scans
            protocols_to_allow: List of protocols to auto-allow
        """
        import time
        
        if protocols_to_allow is None:
            protocols_to_allow = ['ssh', 'dotnet', 'external_network']
        
        print("\n" + "="*80)
        print("Protocol Knock-In Monitor - Auto-Allow Mode")
        print("="*80)
        print(f"Auto-allow: {', '.join(protocols_to_allow)}")
        print(f"Scan interval: {scan_interval}s")
        print("\nWhen protocols are detected, they will be ALLOWED automatically")
        print("Press Ctrl+C to stop\n")
        
        scan_count = 0
        
        try:
            while True:
                scan_count += 1
                print(f"\n[Scan #{scan_count}] {datetime.now().strftime('%H:%M:%S')}")
                print("-"*80)
                
                # Check what's currently blocked
                blocked_protocols = self._get_blocked_protocols()
                
                print(f"   Currently blocked: {len(blocked_protocols)} rules")
                
                # Auto-allow detected protocols
                if 'ssh' in protocols_to_allow and self._is_protocol_blocked('ssh', blocked_protocols):
                    print("\n   🔓 SSH is blocked, knocking it in...")
                    self.knockin_ssh_protocol(execute=True)
                
                if 'dotnet' in protocols_to_allow:
                    for port in [5000, 5001, 8080, 8081, 50051]:
                        if self._is_port_blocked(port, blocked_protocols):
                            print(f"\n   🔓 .NET port {port} is blocked, knocking it in...")
                            self.knockin_dotnet_protocols(execute=True)
                            break  # Only knock in once per scan
                
                if 'external_network' in protocols_to_allow and self._is_subnet_blocked('192.168.50', blocked_protocols):
                    print("\n   🔓 External network is blocked, knocking it in...")
                    self.knockin_external_network(execute=True)
                
                # Check for quarantined files
                quarantine_path = Path.home() / "quarantine_blocked_files"
                if quarantine_path.exists():
                    files = list(quarantine_path.glob("*"))
                    if files:
                        print(f"\n   🔓 Found {len(files)} quarantined files, restoring...")
                        self.restore_quarantined_files(execute=True)
                
                print(f"\n   Summary: {len(self.allowed_protocols)} protocols allowed")
                
                time.sleep(scan_interval)
        
        except KeyboardInterrupt:
            print("\n\n✓ Monitoring stopped")
            print(f"   Total scans: {scan_count}")
    
    def _get_blocked_protocols(self) -> List[str]:
        """Get currently blocked protocols from firewall."""
        try:
            result = subprocess.run(
                ['sudo', 'pfctl', '-s', 'rules', '-a', 'blockcode'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                return result.stdout.split('\n')
            
            return []
        except:
            return []
    
    def _is_protocol_blocked(self, protocol: str, rules: List[str]) -> bool:
        """Check if protocol is currently blocked."""
        if protocol.lower() == 'ssh':
            return any('port 22' in rule and 'block' in rule for rule in rules)
        return False
    
    def _is_port_blocked(self, port: int, rules: List[str]) -> bool:
        """Check if port is currently blocked."""
        return any(f'port {port}' in rule and 'block' in rule for rule in rules)
    
    def _is_subnet_blocked(self, subnet_prefix: str, rules: List[str]) -> bool:
        """Check if subnet is currently blocked."""
        return any(subnet_prefix in rule and 'block' in rule for rule in rules)
    
    def knockin_selective_local_only(self,
                                    local_ip: str = "127.0.0.1",
                                    router_ip: str = "192.168.1.1",
                                    your_subnet: str = "192.168.1.0/24",
                                    external_subnet: str = "192.168.50.0/24",
                                    execute: bool = True) -> Dict[str, Any]:
        """
        Selective knock-in: Allow .NET protocols ONLY from local machine and router.
        Block external networks.
        
        Args:
            local_ip: Your local machine IP
            router_ip: Your ASUS router IP
            your_subnet: Your local subnet
            external_subnet: External subnet to block
            execute: If False, dry run
            
        Returns:
            Result dictionary
        """
        print(f"\n🔓 Selective Knock-In: Local + Router ONLY")
        print(f"   Allow from: {local_ip}, {router_ip}, {your_subnet}")
        print(f"   Block from: {external_subnet}")
        
        rules = f"""# BLOCK external network entirely
block drop from {external_subnet} to any
block drop from any to {external_subnet}

# BLOCK SSH from external
block drop from !{your_subnet} to any port 22

# .NET Protocols: ALLOW from local/router, BLOCK from external
# Port 5000 (ASP.NET Core HTTP)
pass in quick proto tcp from {local_ip} to any port 5000
pass in quick proto tcp from {router_ip} to any port 5000
pass in quick proto tcp from {your_subnet} to any port 5000
block drop from any to any port 5000

# Port 5001 (ASP.NET Core HTTPS)
pass in quick proto tcp from {local_ip} to any port 5001
pass in quick proto tcp from {router_ip} to any port 5001
pass in quick proto tcp from {your_subnet} to any port 5001
block drop from any to any port 5001

# Port 8080 (.NET Remoting)
pass in quick proto tcp from {local_ip} to any port 8080
pass in quick proto tcp from {router_ip} to any port 8080
pass in quick proto tcp from {your_subnet} to any port 8080
block drop from any to any port 8080

# Port 8081 (.NET Remoting alt)
pass in quick proto tcp from {local_ip} to any port 8081
pass in quick proto tcp from {router_ip} to any port 8081
pass in quick proto tcp from {your_subnet} to any port 8081
block drop from any to any port 8081

# Port 50051 (gRPC)
pass in quick proto tcp from {local_ip} to any port 50051
pass in quick proto tcp from {router_ip} to any port 50051
pass in quick proto tcp from {your_subnet} to any port 50051
block drop from any to any port 50051
"""
        
        if not execute:
            print("\n   [DRY RUN] Would apply rules:")
            print(rules)
            return {"status": "dry_run", "rules": rules}
        
        try:
            # Apply rules
            result = subprocess.run(
                ['sudo', 'pfctl', '-a', 'blockcode', '-f', '-'],
                input=rules.encode(),
                capture_output=True,
                timeout=10
            )
            
            if result.returncode == 0:
                print("\n   ✓ Selective rules applied successfully")
                print("\n   Policy:")
                print(f"      ✓ ALLOW .NET from: {local_ip}, {router_ip}, {your_subnet}")
                print(f"      ✗ BLOCK external: {external_subnet}")
                print(f"      ✗ BLOCK SSH from external")
                
                return {
                    "status": "success",
                    "policy": "selective_local_only",
                    "allowed_sources": [local_ip, router_ip, your_subnet],
                    "blocked_sources": [external_subnet],
                    "executed": True,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                print(f"   ✗ Failed: {result.stderr}")
                return {"status": "failed", "error": result.stderr}
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
            return {"status": "error", "error": str(e)}
    
    def create_allow_rules(self,
                          protocols: List[str],
                          execute: bool = True) -> List[Dict]:
        """
        Create firewall PASS (allow) rules for specific protocols.
        
        Instead of blocking, explicitly allow protocols.
        
        Args:
            protocols: List of protocols to allow
            execute: If False, dry run
            
        Returns:
            List of rule results
        """
        print(f"\n🔓 Creating ALLOW rules for protocols...")
        
        rules = []
        
        for protocol in protocols:
            if protocol.lower() == 'ssh':
                rule = self._create_pass_rule(22, "SSH", execute)
                rules.append(rule)
            
            elif protocol.lower() == 'dotnet':
                for port in [5000, 5001, 8080, 8081, 50051]:
                    rule = self._create_pass_rule(port, ".NET", execute)
                    rules.append(rule)
        
        return rules
    
    def _create_pass_rule(self, port: int, protocol_name: str, execute: bool) -> Dict:
        """Create a PASS rule for a port."""
        rule_text = f"pass in quick proto tcp to any port {port}"
        
        if not execute:
            print(f"   [DRY RUN] Would create: {rule_text}")
            return {"status": "dry_run", "port": port, "protocol": protocol_name}
        
        try:
            # Add pass rule
            result = subprocess.run(
                ['sudo', 'pfctl', '-a', 'blockcode', '-f', '-'],
                input=rule_text.encode(),
                capture_output=True,
                timeout=5
            )
            
            if result.returncode == 0:
                print(f"   ✓ PASS rule created for {protocol_name} (port {port})")
                return {"status": "success", "port": port, "protocol": protocol_name}
            else:
                return {"status": "failed", "port": port, "error": result.stderr}
        
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def show_current_firewall_state(self):
        """Display current firewall state."""
        print("\n📋 Current Firewall State")
        print("="*80)
        
        try:
            # Check if pf is enabled
            result = subprocess.run(
                ['sudo', 'pfctl', '-s', 'info'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if 'Status: Enabled' in result.stdout:
                print("Firewall: ENABLED")
            else:
                print("Firewall: DISABLED")
            
            # Show blockcode anchor rules
            result = subprocess.run(
                ['sudo', 'pfctl', '-s', 'rules', '-a', 'blockcode'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                rules = result.stdout.strip()
                if rules:
                    print(f"\nActive rules in 'blockcode' anchor:")
                    print(rules)
                else:
                    print("\nNo rules in 'blockcode' anchor (all protocols allowed)")
        
        except Exception as e:
            print(f"Error: {e}")
        
        print("="*80)


def main():
    """Main entry point."""
    import sys
    
    manager = ProtocolKnockinManager("asus 4c")
    
    print("\n" + "="*80)
    print("Protocol Knock-In Manager - REVERSE of Knockout")
    print("="*80)
    print("\nThis tool will ALLOW/REACTIVATE protocols:")
    print("  • Remove firewall blocks")
    print("  • Allow SSH connections")
    print("  • Allow .NET protocols")
    print("  • Allow external networks")
    print("  • Restore quarantined files")
    print("\n⚠️  This REVERSES security blocks!")
    print("   Only use if you trust the protocols being allowed")
    print("="*80)
    
    if "--knockin-all" in sys.argv:
        # Remove all blocks (allow everything)
        execute = "--execute" in sys.argv
        result = manager.knockin_all_protocols(execute=execute)
        
        if result["status"] == "success":
            print("\n✅ All protocols knocked in (allowed)")
            manager.show_current_firewall_state()
    
    elif "--knockin-ssh" in sys.argv:
        # Allow SSH
        execute = "--execute" in sys.argv
        manager.knockin_ssh_protocol(execute=execute)
    
    elif "--knockin-dotnet" in sys.argv:
        # Allow .NET
        execute = "--execute" in sys.argv
        manager.knockin_dotnet_protocols(execute=execute)
    
    elif "--knockin-external" in sys.argv:
        # Allow external network
        execute = "--execute" in sys.argv
        subnet = "192.168.50.0/24"
        if len(sys.argv) > sys.argv.index("--knockin-external") + 1:
            subnet = sys.argv[sys.argv.index("--knockin-external") + 1]
        manager.knockin_external_network(subnet, execute=execute)
    
    elif "--restore-files" in sys.argv:
        # Restore quarantined files
        execute = "--execute" in sys.argv
        manager.restore_quarantined_files(execute=execute)
    
    elif "--monitor" in sys.argv:
        # Monitor and auto-allow
        protocols = ['ssh', 'dotnet', 'external_network']
        if "--protocols" in sys.argv:
            idx = sys.argv.index("--protocols")
            if idx + 1 < len(sys.argv):
                protocols = sys.argv[idx + 1].split(',')
        
        manager.auto_knockin_on_detection(protocols_to_allow=protocols)
    
    elif "--selective" in sys.argv or "--local-only" in sys.argv:
        # Selective knock-in: Allow from local/router only
        execute = "--execute" in sys.argv
        
        result = manager.knockin_selective_local_only(
            local_ip="127.0.0.1",
            router_ip="192.168.1.1",
            your_subnet="192.168.1.0/24",
            external_subnet="192.168.50.0/24",
            execute=execute
        )
        
        if result["status"] == "success":
            print("\n✅ Selective knock-in applied!")
            manager.show_current_firewall_state()
    
    elif "--show" in sys.argv:
        # Show current state
        manager.show_current_firewall_state()
    
    else:
        print("\nUsage:")
        print("  python protocol_knockin_manager.py --knockin-all [--execute]")
        print("  python protocol_knockin_manager.py --knockin-ssh [--execute]")
        print("  python protocol_knockin_manager.py --knockin-dotnet [--execute]")
        print("  python protocol_knockin_manager.py --knockin-external [subnet] [--execute]")
        print("  python protocol_knockin_manager.py --selective [--execute]  ← RECOMMENDED")
        print("  python protocol_knockin_manager.py --local-only [--execute]  ← RECOMMENDED")
        print("  python protocol_knockin_manager.py --restore-files [--execute]")
        print("  python protocol_knockin_manager.py --monitor [--protocols ssh,dotnet]")
        print("  python protocol_knockin_manager.py --show")
        print("\nExamples:")
        print("  # RECOMMENDED: Allow .NET from local/router only, block external")
        print("  python protocol_knockin_manager.py --selective --execute")
        print("\n  # Remove all firewall blocks (allow everything)")
        print("  python protocol_knockin_manager.py --knockin-all --execute")
        print("\n  # Allow SSH only")
        print("  python protocol_knockin_manager.py --knockin-ssh --execute")
        print("\n  # Show current firewall state")
        print("  python protocol_knockin_manager.py --show")
        print("\n⚠️  Add --execute to actually modify firewall (default is dry-run)")
        print("\n💡 RECOMMENDED: Use --selective for local-only .NET access")
        print("="*80)


if __name__ == "__main__":
    main()
