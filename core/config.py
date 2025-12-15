"""
LocalFlow - Configuration Management
Manage email and payment settings
"""
import os
from pathlib import Path
from typing import Optional


class Config:
    """Configuration manager for LocalFlow"""
    
    def __init__(self, config_file: str = ".env"):
        self.config_file = Path(config_file)
        self.config = {}
        self._load_config()
    
    def _load_config(self):
        """Load configuration from .env file"""
        if not self.config_file.exists():
            return
        
        try:
            with open(self.config_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        self.config[key.strip()] = value.strip()
        except Exception as e:
            print(f"Error loading config: {e}")
    
    def get(self, key: str, default: str = "") -> str:
        """Get configuration value"""
        # Check environment variables first
        env_value = os.getenv(key)
        if env_value:
            return env_value
        
        # Then check config file
        return self.config.get(key, default)
    
    def set(self, key: str, value: str):
        """Set configuration value"""
        self.config[key] = value
    
    def save(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                f.write("# LocalFlow Configuration\n")
                f.write("# Email settings for license key delivery\n\n")
                
                for key, value in self.config.items():
                    f.write(f"{key}={value}\n")
        
        except Exception as e:
            print(f"Error saving config: {e}")
    
    # Email settings
    @property
    def sender_email(self) -> str:
        return self.get("SENDER_EMAIL", "")
    
    @sender_email.setter
    def sender_email(self, value: str):
        self.set("SENDER_EMAIL", value)
    
    @property
    def sender_password(self) -> str:
        return self.get("SENDER_PASSWORD", "")
    
    @sender_password.setter
    def sender_password(self, value: str):
        self.set("SENDER_PASSWORD", value)
    
    @property
    def smtp_server(self) -> str:
        return self.get("SMTP_SERVER", "smtp.gmail.com")
    
    @smtp_server.setter
    def smtp_server(self, value: str):
        self.set("SMTP_SERVER", value)
    
    @property
    def smtp_port(self) -> int:
        return int(self.get("SMTP_PORT", "587"))
    
    @smtp_port.setter
    def smtp_port(self, value: int):
        self.set("SMTP_PORT", str(value))
    
    # Ko-fi settings
    @property
    def kofi_username(self) -> str:
        return self.get("KOFI_USERNAME", "elghetto")
    
    @kofi_username.setter
    def kofi_username(self, value: str):
        self.set("KOFI_USERNAME", value)
    
    @property
    def license_price(self) -> float:
        return float(self.get("LICENSE_PRICE", "10.0"))
    
    @license_price.setter
    def license_price(self, value: float):
        self.set("LICENSE_PRICE", str(value))
