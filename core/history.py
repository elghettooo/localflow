"""
LocalFlow - History Management
Tracks rename operations for undo functionality
"""
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Tuple


class HistoryManager:
    """Manages operation history for undo functionality"""
    
    def __init__(self, history_file: str = "history.json"):
        self.history_file = Path(history_file)
        self.history: List[Dict] = []
        self._load_history()
    
    def _load_history(self):
        """Load history from file"""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except Exception:
                self.history = []
        else:
            self.history = []
    
    def _save_history(self):
        """Save history to file"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving history: {e}")
    
    def add_operation(self, operation_type: str, mappings: List[Dict[str, str]]):
        """
        Add operation to history
        
        Args:
            operation_type: Type of operation (e.g., 'rename', 'watch_rename')
            mappings: List of {old_path, new_path} dictionaries
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": operation_type,
            "mappings": mappings
        }
        
        self.history.append(entry)
        self._save_history()
        
        # Keep only last 100 operations
        if len(self.history) > 100:
            self.history = self.history[-100:]
            self._save_history()
    
    def get_last_operation(self) -> Optional[Dict]:
        """Get the last operation from history"""
        if self.history:
            return self.history[-1]
        return None
    
    def undo_last_operation(self) -> Tuple[bool, str, List[str]]:
        """
        Undo the last rename operation
        
        Returns:
            Tuple of (success, message, failed_files)
        """
        last_op = self.get_last_operation()
        if not last_op:
            return False, "No operation to undo", []
        
        try:
            failed = []
            success_count = 0
            
            # Reverse the mappings (new_path -> old_path)
            for mapping in reversed(last_op["mappings"]):
                old_path = Path(mapping["old_path"])
                new_path = Path(mapping["new_path"])
                
                # Safety checks
                if not new_path.exists():
                    failed.append(f"{new_path.name} (not found)")
                    continue
                
                if old_path.exists():
                    failed.append(f"{old_path.name} (already exists)")
                    continue
                
                # Safe to undo
                new_path.rename(old_path)
                success_count += 1
            
            # Remove from history only if all succeeded
            if not failed:
                self.history.pop()
                self._save_history()
                return True, f"Undo successful ({success_count} files)", []
            else:
                # Partial success - keep in history
                return False, f"Undo partial ({success_count} ok, {len(failed)} failed)", failed
        
        except Exception as e:
            return False, f"Error during undo: {e}", []
    
    def clear_history(self):
        """Clear all history"""
        self.history = []
        self._save_history()
    
    def get_history(self, limit: int = 10) -> List[Dict]:
        """Get recent history entries"""
        return self.history[-limit:]
