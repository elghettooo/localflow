"""
LocalFlow - Batch File Renamer
Safe batch renaming with preview and pattern support
"""
import os
import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from .license import LicenseManager
from .history import HistoryManager


class FileRenamer:
    """Batch file renaming with pattern support"""
    
    def __init__(self, license_manager: Optional[LicenseManager] = None,
                 history_manager: Optional[HistoryManager] = None):
        self.license_manager = license_manager or LicenseManager()
        self.history_manager = history_manager or HistoryManager()
        self._frozen_timestamp = None  # For consistent preview/apply timestamps
    
    def parse_pattern(self, pattern: str, filename: str, counter: int, 
                     use_frozen_time: bool = False) -> str:
        """
        Parse rename pattern with variables
        
        Supported variables:
        - {name}: original filename without extension
        - {ext}: file extension
        - {counter}: sequential counter
        - {date}: current date (YYYY-MM-DD)
        - {time}: current time (HH-MM-SS)
        """
        path = Path(filename)
        name_without_ext = path.stem
        extension = path.suffix
        
        # Use frozen or current timestamp
        if use_frozen_time and self._frozen_timestamp:
            timestamp = self._frozen_timestamp
        else:
            timestamp = datetime.now()
        
        # Replace pattern variables
        result = pattern
        result = result.replace("{name}", name_without_ext)
        result = result.replace("{ext}", extension.lstrip('.'))
        result = result.replace("{counter}", str(counter).zfill(3))
        result = result.replace("{date}", timestamp.strftime("%Y-%m-%d"))
        result = result.replace("{time}", timestamp.strftime("%H-%M-%S"))
        
        # Add extension if not in pattern
        if not result.endswith(extension):
            result += extension
        
        return result
    
    def preview_rename(self, folder: str, pattern: str) -> List[Dict[str, str]]:
        """
        Preview rename operation without applying changes
        
        Returns:
            List of dictionaries with 'old_name', 'new_name', 'status'
        """
        folder_path = Path(folder)
        if not folder_path.exists() or not folder_path.is_dir():
            raise ValueError(f"Invalid folder: {folder}")
        
        # Freeze timestamp for consistent preview
        self._frozen_timestamp = datetime.now()
        
        # Get all files in folder (not subdirectories)
        files = [f for f in folder_path.iterdir() if f.is_file()]
        
        # Apply license limits
        limits = self.license_manager.get_limits()
        rename_limit = limits["rename_limit"]
        
        if rename_limit and len(files) > rename_limit:
            files = files[:rename_limit]
        
        # Generate preview
        preview = []
        new_names = []
        
        for idx, file in enumerate(files, start=1):
            old_name = file.name
            new_name = self.parse_pattern(pattern, old_name, idx, use_frozen_time=True)
            new_path = folder_path / new_name
            
            # Check for collisions
            status = "ok"
            if new_name in new_names:
                status = "collision"
            elif new_path.exists() and new_path != file:
                status = "exists"
            
            preview.append({
                "old_name": old_name,
                "new_name": new_name,
                "status": status,
                "old_path": str(file),
                "new_path": str(new_path)
            })
            
            new_names.append(new_name)
        
        return preview
    
    def apply_rename(self, folder: str, pattern: str) -> Tuple[bool, str, List[Dict]]:
        """
        Apply rename operation
        
        Returns:
            Tuple of (success, message, mappings)
        """
        try:
            preview = self.preview_rename(folder, pattern)
            
            # Check for errors
            errors = [p for p in preview if p["status"] != "ok"]
            if errors:
                self._frozen_timestamp = None  # Clear frozen timestamp
                return False, f"Cannot rename: {len(errors)} conflicts found", []
            
            # Apply renames
            mappings = []
            for item in preview:
                old_path = Path(item["old_path"])
                new_path = Path(item["new_path"])
                
                if old_path != new_path:
                    old_path.rename(new_path)
                    mappings.append({
                        "old_path": str(old_path),
                        "new_path": str(new_path)
                    })
            
            # Save to history
            if mappings:
                self.history_manager.add_operation("rename", mappings)
            
            # Clear frozen timestamp after successful apply
            self._frozen_timestamp = None
            
            return True, f"Successfully renamed {len(mappings)} files", mappings
        
        except Exception as e:
            self._frozen_timestamp = None  # Clear on error too
            return False, f"Error: {str(e)}", []
    
    def undo_last_rename(self) -> Tuple[bool, str]:
        """
        Undo last rename operation
        
        Returns:
            Tuple of (success, message)
        """
        success, message, failed = self.history_manager.undo_last_operation()
        return success, message
