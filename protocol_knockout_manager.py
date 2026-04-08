"""Protocol Knockout Manager - Identify and block .NET protocols, SSH, and file types.

Manages network protocols by:
1. Identifying .NET protocol traffic
2. Blocking .lib, .sol, .h file transfers
3. Knocking out SSH protocol connections
4. Creating firewall rules dynamically
"""

import subprocess
import json
import re
from datetime import datetime
from typing import Dict, Any, List, Set, Optional
from pathlib import Path


class ProtocolKnockoutManager:
    """Manage and knockout network protocols and file transfers."""
    
    def __init__(self, network_name: str = "asus 4c"):
        """
        Initialize protocol knockout manager.
        
        Args:
            network_name: Target network name
        """
        self.network_name = network_name
        self.blocked_protocols = set()
        self.blocked_file_extensions = {'.lib', '.sol', '.h'}
        self.blocked_ports = set()
        self.active_blocks = []
        
        print(f"🔒 Protocol Knockout Manager initialized")
        print(f"   Network: {network_name}")
        print(f"   Blocked file types: {', '.join(self.blocked_file_extensions)}")
    
    def identify_dotnet_protocols(self) -> List[Dict[str, Any]]:
        """
        Identify .NET protocol traffic on network.
        
        Detects:
        - .NET Remoting (TCP 8080, 8081)
        - WCF (Windows Communication Foundation)
        - ASP.NET (port 5000, 5001)
        - gRPC (.NET) (port 50051)
        """
        print("\n🔍 Identifying .NET protocol traffic...")
        
        dotnet_protocols = []
        dotnet_ports = [
            5000,   # ASP.NET Kestrel
            5001,   # ASP.NET HTTPS
            8080,   # .NET Remoting
            8081,   # .NET Remoting alt
            50051,  # gRPC
            443,    # HTTPS (may be .NET)
        ]
        
        try:
            # Check active connections
            result = subprocess.run(
                ['netstat', '-an', '-p', 'tcp'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                
                for line in lines:
                    for port in dotnet_ports:
                        port_pattern = f'\\.{port}\\s'
                        if re.search(port_pattern, line) and 'ESTABLISHED' in line:
                            parts = line.split()
                            if len(parts) >= 5:
                                local = parts[3]
                                remote = parts[4]
                                
                                dotnet_protocols.append({
                                    "local": local,
                                    "remote": remote,
                                    "port": port,
                                    "protocol": self._identify_dotnet_service(port),
                                    "timestamp": datetime.now().isoformat()
                                })
                
                print(f"   ✓ Found {len(dotnet_protocols)} .NET protocol connections")
                
                if dotnet_protocols:
                    print("\n   .NET Protocols Detected:")
                    for proto in dotnet_protocols:
                        print(f"      → {proto['protocol']} on port {proto['port']}")
                        print(f"        {proto['local']} ↔ {proto['remote']}")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return dotnet_protocols
    
    def _identify_dotnet_service(self, port: int) -> str:
        """Identify .NET service by port."""
        services = {
            5000: "ASP.NET Core (HTTP)",
            5001: "ASP.NET Core (HTTPS)",
            8080: ".NET Remoting",
            8081: ".NET Remoting (alt)",
            50051: "gRPC (.NET)",
            443: "HTTPS (possible .NET)"
        }
        return services.get(port, "Unknown .NET service")
    
    def identify_ssh_connections(self) -> List[Dict[str, Any]]:
        """
        Identify active SSH connections (port 22).
        
        Returns:
            List of SSH connections
        """
        print("\n🔍 Identifying SSH protocol connections...")
        
        ssh_connections = []
        
        try:
            result = subprocess.run(
                ['netstat', '-an', '-p', 'tcp'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                
                for line in lines:
                    # Look for port 22 (SSH)
                    if '.22' in line or ':22' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            local = parts[3]
                            remote = parts[4]
                            state = parts[5] if len(parts) > 5 else "UNKNOWN"
                            
                            ssh_connections.append({
                                "local": local,
                                "remote": remote,
                                "state": state,
                                "protocol": "SSH",
                                "port": 22,
                                "timestamp": datetime.now().isoformat()
                            })
                
                print(f"   ✓ Found {len(ssh_connections)} SSH connections")
                
                if ssh_connections:
                    print("\n   Active SSH Connections:")
                    for conn in ssh_connections:
                        print(f"      → {conn['local']} ↔ {conn['remote']}")
                        print(f"        State: {conn['state']}")
        
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        return ssh_connections
    
    def scan_for_blocked_files(self, 
                              scan_paths: List[str] = None) -> List[Dict[str, Any]]:
        """
        Scan for .lib, .sol, .h files being transferred or accessed.
        
        Args:
            scan_paths: Paths to scan (default: common transfer directories)
            
        Returns:
            List of blocked file detections
        """
        if scan_paths is None:
            scan_paths = [
                str(Path.home() / "Downloads"),
                str(Path.home() / "Documents"),
                "/tmp"
            ]
        
        print(f"\n🔍 Scanning for blocked file types (.lib, .sol, .h)...")
        
        detected_files = []
        
        for scan_path in scan_paths:
            path = Path(scan_path)
            if not path.exists():
                continue
            
            for ext in self.blocked_file_extensions:
                try:
                    # Find files with blocked extensions
                    files = list(path.glob(f"**/*{ext}"))
                    
                    for file in files:
                        # Check if recently modified (last 24 hours)
                        mtime = file.stat().st_mtime
                        age_hours = (datetime.now().timestamp() - mtime) / 3600
                        
                        if age_hours < 24:  # Recent file
                            detected_files.append({
                                "path": str(file),
                                "extension": ext,
                                "size": file.stat().st_size,
                                "modified": datetime.fromtimestamp(mtime).isoformat(),
                                "age_hours": round(age_hours, 2),
                                "status": "DETECTED"
                            })
                except Exception as e:
                    pass
        
        print(f"   ✓ Found {len(detected_files)} recently accessed blocked files")
        
        if detected_files:
            print("\n   Blocked File Types Detected:")
            for file_info in detected_files[:10]:  # Show first 10
                print(f"      → {Path(file_info['path']).name}")
                print(f"        Extension: {file_info['extension']}, Age: {file_info['age_hours']}h")
        
        return detected_files
    
    def knockout_ssh_protocol(self, 
                             remote_ip: Optional[str] = None,
                             dry_run: bool = True) -> Dict[str, Any]:
        """
        Knockout (block) SSH protocol connections.
        
        Args:
            remote_ip: Specific IP to block, or None for all SSH
            dry_run: If True, only show commands without executing
            
        Returns:
            Knockout result
        """
        print(f"\n🔨 Knocking out SSH protocol...")
        
        if remote_ip:
            target = f"from {remote_ip} to any port 22"
            command = f"block drop from {remote_ip} to any port 22"
        else:
            target = "all SSH (port 22)"
            command = "block drop from any to any port 22"
        
        print(f"   Target: {target}")
        
        if dry_run:
            print(f"   [DRY RUN] Would execute:")
            print(f"      sudo pfctl -e")
            print(f"      echo '{command}' | sudo pfctl -a blockcode -f -")
            
            result = {
                "status": "dry_run",
                "target": target,
                "command": command,
                "executed": False
            }
        else:
            try:
                # Enable pf firewall
                subprocess.run(['sudo', 'pfctl', '-e'], 
                             capture_output=True, timeout=5)
                
                # Add block rule
                rule = f"{command}\n".encode()
                result_cmd = subprocess.run(
                    ['sudo', 'pfctl', '-a', 'blockcode', '-f', '-'],
                    input=rule,
                    capture_output=True,
                    timeout=5
                )
                
                result = {
                    "status": "executed" if result_cmd.returncode == 0 else "failed",
                    "target": target,
                    "command": command,
                    "executed": True
                }
                
                if result_cmd.returncode == 0:
                    print(f"   ✓ SSH protocol knocked out: {target}")
                    self.blocked_ports.add(22)
                    self.active_blocks.append(result)
                else:
                    print(f"   ✗ Failed to block SSH")
            
            except Exception as e:
                result = {
                    "status": "error",
                    "error": str(e),
                    "executed": False
                }
                print(f"   ✗ Error: {e}")
        
        return result
    
    def knockout_dotnet_protocol(self, 
                                port: int,
                                dry_run: bool = True) -> Dict[str, Any]:
        """
        Knockout (block) .NET protocol on specific port.
        
        Args:
            port: Port to block
            dry_run: If True, only show commands without executing
            
        Returns:
            Knockout result
        """
        print(f"\n🔨 Knocking out .NET protocol on port {port}...")
        
        command = f"block drop from any to any port {port}"
        
        if dry_run:
            print(f"   [DRY RUN] Would execute:")
            print(f"      echo '{command}' | sudo pfctl -a blockcode -f -")
            
            result = {
                "status": "dry_run",
                "port": port,
                "protocol": ".NET",
                "executed": False
            }
        else:
            try:
                rule = f"{command}\n".encode()
                result_cmd = subprocess.run(
                    ['sudo', 'pfctl', '-a', 'blockcode', '-f', '-'],
                    input=rule,
                    capture_output=True,
                    timeout=5
                )
                
                result = {
                    "status": "executed" if result_cmd.returncode == 0 else "failed",
                    "port": port,
                    "protocol": ".NET",
                    "executed": True
                }
                
                if result_cmd.returncode == 0:
                    print(f"   ✓ .NET protocol knocked out on port {port}")
                    self.blocked_ports.add(port)
                    self.active_blocks.append(result)
            
            except Exception as e:
                result = {"status": "error", "error": str(e)}
                print(f"   ✗ Error: {e}")
        
        return result
    
    def quarantine_blocked_files(self, 
                                files: List[Dict],
                                quarantine_dir: str = None,
                                dry_run: bool = True) -> Dict[str, Any]:
        """
        Quarantine detected .lib, .sol, .h files.
        
        Args:
            files: List of file dictionaries from scan
            quarantine_dir: Directory to move files to
            dry_run: If True, only show actions
            
        Returns:
            Quarantine result
        """
        if quarantine_dir is None:
            quarantine_dir = str(Path.home() / "quarantine_blocked_files")
        
        print(f"\n🔒 Quarantining blocked files...")
        print(f"   Target: {len(files)} files")
        print(f"   Quarantine: {quarantine_dir}")
        
        if dry_run:
            print(f"\n   [DRY RUN] Would quarantine:")
            for file_info in files[:5]:
                print(f"      → {file_info['path']}")
            
            result = {
                "status": "dry_run",
                "file_count": len(files),
                "executed": False
            }
        else:
            try:
                # Create quarantine directory
                Path(quarantine_dir).mkdir(parents=True, exist_ok=True)
                
                quarantined = []
                for file_info in files:
                    source = Path(file_info['path'])
                    if source.exists():
                        dest = Path(quarantine_dir) / source.name
                        source.rename(dest)
                        quarantined.append(str(source))
                
                result = {
                    "status": "success",
                    "quarantined": len(quarantined),
                    "files": quarantined,
                    "location": quarantine_dir,
                    "executed": True
                }
                
                print(f"   ✓ Quarantined {len(quarantined)} files to {quarantine_dir}")
            
            except Exception as e:
                result = {"status": "error", "error": str(e)}
                print(f"   ✗ Error: {e}")
        
        return result
    
    def create_firewall_rules(self, 
                             protocols: List[str],
                             dry_run: bool = True) -> List[Dict]:
        """
        Create macOS firewall rules to block protocols.
        
        Args:
            protocols: List of protocols to block (ssh, dotnet, etc.)
            dry_run: If True, show commands without executing
            
        Returns:
            List of rule results
        """
        print(f"\n🛡️  Creating firewall rules...")
        
        rules = []
        
        for protocol in protocols:
            if protocol.lower() == 'ssh':
                rule = self.knockout_ssh_protocol(dry_run=dry_run)
                rules.append(rule)
            
            elif protocol.lower() == 'dotnet':
                # Block common .NET ports
                for port in [5000, 5001, 8080, 8081, 50051]:
                    rule = self.knockout_dotnet_protocol(port, dry_run=dry_run)
                    rules.append(rule)
            
            elif protocol.lower() == 'all':
                # Block everything
                print(f"   ⚠️  Blocking ALL external protocols")
        
        return rules
    
    def monitor_and_knockout(self,
                           auto_block: bool = False,
                           interval: int = 30):
        """
        Continuously monitor and knockout detected protocols.
        
        Args:
            auto_block: If True, automatically block detected protocols
            interval: Seconds between scans
        """
        import time
        
        print("\n" + "="*80)
        print("Protocol Knockout Monitor - Continuous Mode")
        print("="*80)
        print(f"Auto-block: {'ENABLED' if auto_block else 'DISABLED'}")
        print(f"Interval: {interval}s")
        print("\nPress Ctrl+C to stop\n")
        
        scan_count = 0
        
        try:
            while True:
                scan_count += 1
                print(f"\n[Scan #{scan_count}] {datetime.now().strftime('%H:%M:%S')}")
                print("-"*80)
                
                # 1. Identify .NET protocols
                dotnet_conns = self.identify_dotnet_protocols()
                
                # 2. Identify SSH connections
                ssh_conns = self.identify_ssh_connections()
                
                # 3. Scan for blocked files
                blocked_files = self.scan_for_blocked_files()
                
                # 4. Auto-block if enabled
                if auto_block:
                    if dotnet_conns:
                        print("\n   🔨 Auto-blocking .NET protocols...")
                        self.create_firewall_rules(['dotnet'], dry_run=False)
                    
                    if ssh_conns:
                        print("\n   🔨 Auto-blocking SSH connections...")
                        for conn in ssh_conns:
                            remote_ip = conn['remote'].split('.')[0:4]
                            if len(remote_ip) == 4:
                                remote_ip = '.'.join(remote_ip[:4])
                                self.knockout_ssh_protocol(remote_ip, dry_run=False)
                    
                    if blocked_files:
                        print("\n   🔒 Auto-quarantining blocked files...")
                        self.quarantine_blocked_files(blocked_files, dry_run=False)
                
                print(f"\n   Summary:")
                print(f"      .NET protocols: {len(dotnet_conns)}")
                print(f"      SSH connections: {len(ssh_conns)}")
                print(f"      Blocked files: {len(blocked_files)}")
                
                time.sleep(interval)
        
        except KeyboardInterrupt:
            print("\n\n✓ Monitoring stopped")
            print(f"   Total scans: {scan_count}")
    
    def show_active_blocks(self):
        """Display currently active blocks."""
        print("\n📋 Active Protocol Blocks")
        print("="*80)
        
        if not self.active_blocks:
            print("No active blocks")
        else:
            for block in self.active_blocks:
                print(f"• {block.get('protocol', 'Unknown')} - {block.get('target', 'N/A')}")
                print(f"  Status: {block['status']}")
                print(f"  Command: {block.get('command', 'N/A')}")
                print()
        
        if self.blocked_ports:
            print(f"Blocked ports: {', '.join(map(str, self.blocked_ports))}")
        
        print("="*80)
    
    def remove_all_blocks(self, dry_run: bool = True):
        """Remove all firewall blocks."""
        print("\n🔓 Removing all protocol blocks...")
        
        if dry_run:
            print("   [DRY RUN] Would execute:")
            print("      sudo pfctl -a blockcode -F all")
        else:
            try:
                subprocess.run(
                    ['sudo', 'pfctl', '-a', 'blockcode', '-F', 'all'],
                    capture_output=True,
                    timeout=5
                )
                
                self.blocked_ports.clear()
                self.active_blocks.clear()
                
                print("   ✓ All blocks removed")
            except Exception as e:
                print(f"   ✗ Error: {e}")
    
    def generate_knockout_report(self) -> Dict[str, Any]:
        """Generate complete protocol knockout report."""
        report = {
            "timestamp": datetime.now().isoformat(),
            "network": self.network_name,
            "scans": {
                "dotnet_protocols": self.identify_dotnet_protocols(),
                "ssh_connections": self.identify_ssh_connections(),
                "blocked_files": self.scan_for_blocked_files()
            },
            "blocks": {
                "active_blocks": self.active_blocks,
                "blocked_ports": list(self.blocked_ports),
                "blocked_extensions": list(self.blocked_file_extensions)
            }
        }
        
        return report


def main():
    """Main entry point."""
    import sys
    
    manager = ProtocolKnockoutManager("asus 4c")
    
    print("\n" + "="*80)
    print("Protocol Knockout Manager")
    print("="*80)
    print("\nThis tool will:")
    print("  1. Identify .NET protocol traffic")
    print("  2. Identify SSH connections")
    print("  3. Scan for .lib, .sol, .h files")
    print("  4. Create firewall rules to block protocols")
    print("\n⚠️  WARNING: Blocking protocols can disrupt legitimate services!")
    print("   Use --dry-run to preview actions first")
    print("="*80)
    
    if "--scan" in sys.argv:
        # Scan only (no blocking)
        print("\n📊 SCAN MODE (no blocking)")
        print("="*80)
        
        report = manager.generate_knockout_report()
        
        # Export report
        filename = f"protocol_knockout_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n✓ Report saved: {filename}")
        
        # Show summary
        total_issues = (
            len(report["scans"]["dotnet_protocols"]) +
            len(report["scans"]["ssh_connections"]) +
            len(report["scans"]["blocked_files"])
        )
        
        print("\n" + "="*80)
        print("SUMMARY")
        print("="*80)
        print(f".NET protocols: {len(report['scans']['dotnet_protocols'])}")
        print(f"SSH connections: {len(report['scans']['ssh_connections'])}")
        print(f"Blocked files: {len(report['scans']['blocked_files'])}")
        print(f"Total: {total_issues}")
        print("="*80)
    
    elif "--knockout-ssh" in sys.argv:
        # Block SSH
        dry_run = "--execute" not in sys.argv
        manager.knockout_ssh_protocol(dry_run=dry_run)
    
    elif "--knockout-dotnet" in sys.argv:
        # Block .NET
        dry_run = "--execute" not in sys.argv
        manager.create_firewall_rules(['dotnet'], dry_run=dry_run)
    
    elif "--knockout-all" in sys.argv:
        # Block everything
        dry_run = "--execute" not in sys.argv
        manager.create_firewall_rules(['ssh', 'dotnet'], dry_run=dry_run)
    
    elif "--monitor" in sys.argv:
        # Continuous monitoring
        auto_block = "--auto-block" in sys.argv
        manager.monitor_and_knockout(auto_block=auto_block)
    
    elif "--remove-blocks" in sys.argv:
        # Remove all blocks
        dry_run = "--execute" not in sys.argv
        manager.remove_all_blocks(dry_run=dry_run)
    
    else:
        print("\nUsage:")
        print("  python protocol_knockout_manager.py --scan")
        print("  python protocol_knockout_manager.py --knockout-ssh [--execute]")
        print("  python protocol_knockout_manager.py --knockout-dotnet [--execute]")
        print("  python protocol_knockout_manager.py --knockout-all [--execute]")
        print("  python protocol_knockout_manager.py --monitor [--auto-block]")
        print("  python protocol_knockout_manager.py --remove-blocks [--execute]")
        print("\n  Add --execute to actually run blocking commands (default is dry-run)")
        print("  Add --auto-block to automatically block detected protocols")
        print("\n⚠️  Use with caution - blocking can break legitimate services!")
        print("="*80)


if __name__ == "__main__":
    main()
