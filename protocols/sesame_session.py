"""Sesame Session Management Protocol.

Based on: Signal Sesame specification
Used for: Managing multiple device sessions in breach detection
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta


class SesameSession:
    """
    Sesame session management for asynchronous messaging.
    
    Manages:
    - Multiple device sessions
    - Session activation/deactivation
    - Message retry and delivery
    """
    
    def __init__(self, user_id: str, device_id: str):
        """
        Initialize Sesame session manager.
        
        Args:
            user_id: User identifier
            device_id: Device identifier
        """
        self.user_id = user_id
        self.device_id = device_id
        self.user_records = {}  # UserID -> UserRecord
        self.device_records = {}  # DeviceID -> DeviceRecord
        self.message_records = {}  # MessageID -> MessageRecord
    
    def create_user_record(self, user_id: str, identity_key: str) -> Dict:
        """Create or update user record."""
        user_record = {
            "user_id": user_id,
            "identity_key": identity_key,
            "devices": {},
            "stale": False,
            "created_at": datetime.now().isoformat()
        }
        
        self.user_records[user_id] = user_record
        return user_record
    
    def create_device_record(self,
                            user_id: str,
                            device_id: str,
                            device_key: str) -> Dict:
        """Create or update device record."""
        device_record = {
            "device_id": device_id,
            "device_key": device_key,
            "active_session": None,
            "inactive_sessions": [],
            "stale": False,
            "created_at": datetime.now().isoformat()
        }
        
        if user_id in self.user_records:
            self.user_records[user_id]["devices"][device_id] = device_record
        
        self.device_records[device_id] = device_record
        return device_record
    
    def insert_session(self,
                      user_id: str,
                      device_id: str,
                      session_data: Dict) -> bool:
        """
        Insert new session into device record.
        
        New session becomes active, previous active moves to inactive list.
        """
        if user_id not in self.user_records:
            return False
        
        device_record = self.user_records[user_id]["devices"].get(device_id)
        if not device_record:
            return False
        
        # Move current active to inactive
        if device_record["active_session"]:
            device_record["inactive_sessions"].insert(0, device_record["active_session"])
        
        # Set new active session
        device_record["active_session"] = {
            "session_id": session_data.get("session_id"),
            "session_key": session_data.get("session_key"),
            "created_at": datetime.now().isoformat(),
            "last_used": datetime.now().isoformat()
        }
        
        # Limit inactive sessions (keep last 10)
        if len(device_record["inactive_sessions"]) > 10:
            device_record["inactive_sessions"] = device_record["inactive_sessions"][:10]
        
        return True
    
    def activate_session(self,
                        user_id: str,
                        device_id: str,
                        session_id: str) -> bool:
        """
        Activate an inactive session.
        
        Moves session from inactive list to active.
        """
        if user_id not in self.user_records:
            return False
        
        device_record = self.user_records[user_id]["devices"].get(device_id)
        if not device_record:
            return False
        
        # Find session in inactive list
        for i, session in enumerate(device_record["inactive_sessions"]):
            if session.get("session_id") == session_id:
                # Move to active
                old_active = device_record["active_session"]
                device_record["active_session"] = session
                device_record["inactive_sessions"].pop(i)
                
                # Move old active to inactive
                if old_active:
                    device_record["inactive_sessions"].insert(0, old_active)
                
                return True
        
        return False
    
    def mark_stale(self, user_id: str = None, device_id: str = None):
        """Mark user or device record as stale."""
        if user_id and user_id in self.user_records:
            self.user_records[user_id]["stale"] = True
            self.user_records[user_id]["stale_since"] = datetime.now().isoformat()
        
        if device_id and device_id in self.device_records:
            self.device_records[device_id]["stale"] = True
            self.device_records[device_id]["stale_since"] = datetime.now().isoformat()
    
    def cleanup_stale_records(self, max_latency: timedelta = timedelta(hours=24)):
        """
        Clean up stale records older than max_latency.
        
        Args:
            max_latency: Maximum time to keep stale records
        """
        now = datetime.now()
        
        # Clean user records
        to_delete = []
        for user_id, record in self.user_records.items():
            if record.get("stale"):
                stale_since = datetime.fromisoformat(record.get("stale_since", now.isoformat()))
                if now - stale_since > max_latency:
                    to_delete.append(user_id)
        
        for user_id in to_delete:
            del self.user_records[user_id]
        
        return len(to_delete)
    
    def get_active_session(self, user_id: str, device_id: str) -> Optional[Dict]:
        """Get active session for a device."""
        if user_id not in self.user_records:
            return None
        
        device_record = self.user_records[user_id]["devices"].get(device_id)
        if not device_record:
            return None
        
        return device_record.get("active_session")
    
    def get_all_sessions(self) -> Dict[str, Any]:
        """Get all session statistics."""
        total_users = len(self.user_records)
        total_devices = sum(len(ur["devices"]) for ur in self.user_records.values())
        total_active = sum(
            1 for ur in self.user_records.values()
            for dr in ur["devices"].values()
            if dr.get("active_session")
        )
        total_inactive = sum(
            len(dr.get("inactive_sessions", []))
            for ur in self.user_records.values()
            for dr in ur["devices"].values()
        )
        
        return {
            "total_users": total_users,
            "total_devices": total_devices,
            "active_sessions": total_active,
            "inactive_sessions": total_inactive
        }
    
    # Helper methods (placeholders)
    def _generate_ec_key(self) -> Dict[str, str]:
        """Generate elliptic curve key (placeholder)."""
        private = hashlib.sha256(os.urandom(32)).hexdigest()
        public = hashlib.sha256(private.encode()).hexdigest()
        return {"private": private, "public": public}
    
    def _generate_pqkem_key(self) -> Dict[str, str]:
        """Generate post-quantum KEM key (placeholder)."""
        private = hashlib.sha512(os.urandom(64)).hexdigest()
        public = hashlib.sha512(private.encode()).hexdigest()
        return {"private": private, "public": public}
    
    def _sign_xeddsa(self, private_key: str, message: str) -> str:
        """XEdDSA signature (placeholder)."""
        return hashlib.sha256((private_key + message).encode()).hexdigest()
