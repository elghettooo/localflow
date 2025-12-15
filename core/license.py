"""
LocalFlow - Offline License System
Manages FREE/PRO tier validation using machine-specific licensing
"""
import os
import json
import hashlib
import uuid
from pathlib import Path
from typing import Literal

LicenseType = Literal["FREE", "PRO"]


class LicenseManager:
    """Manages offline licensing for LocalFlow"""
    
    def __init__(self, license_file: str = "license.key"):
        self.license_file = Path(license_file)
        self._license_type: LicenseType = "FREE"
        self._load_license()
    
    def get_machine_id(self) -> str:
        """Generate unique machine identifier for Windows"""
        # Use MAC address as machine ID
        mac = uuid.getnode()
        machine_id = hashlib.sha256(str(mac).encode()).hexdigest()
        return machine_id
    
    def _load_license(self):
        """Load and validate license from file"""
        if not self.license_file.exists():
            self._license_type = "FREE"
            return
        
        try:
            with open(self.license_file, 'r') as f:
                data = json.load(f)
            
            # Validate license
            if self._validate_license(data):
                self._license_type = "PRO"
            else:
                self._license_type = "FREE"
        except Exception:
            self._license_type = "FREE"
    
    def _validate_license(self, data: dict) -> bool:
        """Validate license data against machine ID"""
        try:
            machine_id = data.get("machine_id")
            license_key = data.get("license_key")
            
            # Check if machine ID matches
            if machine_id != self.get_machine_id():
                return False
            
            # Validate license key format (simple hash check)
            expected_key = self._generate_license_key(machine_id)
            return license_key == expected_key
        except Exception:
            return False
    
    def _generate_license_key(self, machine_id: str) -> str:
        """Generate license key from machine ID"""
        # Simple key generation (in production, use more sophisticated method)
        secret = "LOCALFLOW_PRO_2024"
        combined = f"{machine_id}{secret}"
        return hashlib.sha256(combined.encode()).hexdigest()
    
    def activate_pro(self, license_key: str) -> bool:
        """Activate PRO license with provided key"""
        machine_id = self.get_machine_id()
        expected_key = self._generate_license_key(machine_id)
        
        if license_key == expected_key:
            # Save license
            data = {
                "machine_id": machine_id,
                "license_key": license_key,
                "type": "PRO"
            }
            
            with open(self.license_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            self._license_type = "PRO"
            return True
        
        return False
    
    def generate_license_key(self) -> str:
        """Generate PRO license key for current machine (for distribution)"""
        machine_id = self.get_machine_id()
        return self._generate_license_key(machine_id)
    
    def generate_kofi_url(self, amount: float = 10.0) -> str:
        """Generate Ko-fi donation URL with machine ID"""
        machine_id = self.get_machine_id()
        # Ko-fi username - update this with actual username
        kofi_username = "elghetto"
        
        # Create message with machine ID
        message = f"LocalFlow PRO License - Machine ID: {machine_id}"
        
        # Ko-fi URL format
        url = f"https://ko-fi.com/{kofi_username}"
        
        return url
    
    def get_machine_id_display(self) -> str:
        """Get formatted machine ID for display"""
        machine_id = self.get_machine_id()
        # Show first 16 chars for easy copying
        return machine_id[:32]

    
    def get_license_type(self) -> LicenseType:
        """Get current license type"""
        return self._license_type
    
    def is_pro(self) -> bool:
        """Check if PRO license is active"""
        return self._license_type == "PRO"
    
    def get_limits(self) -> dict:
        """Get current tier limits"""
        if self.is_pro():
            return {
                "rename_limit": None,  # Unlimited
                "csv_row_limit": None,  # Unlimited
                "pdf_watermark": False,
                "data_entry_limit": None,  # Unlimited
                "data_export_limit": None,  # Unlimited
                "data_import_limit": None   # Unlimited
            }
        else:
            return {
                "rename_limit": 50,
                "csv_row_limit": 100,
                "pdf_watermark": True,
                "data_entry_limit": 50,     # Max 50 entries
                "data_export_limit": 50,    # Max 50 entries per export
                "data_import_limit": 20     # Max 20 entries per import
            }
    
    def get_status(self) -> dict:
        """Get license status information"""
        return {
            "type": self._license_type,
            "machine_id": self.get_machine_id(),
            "limits": self.get_limits()
        }
