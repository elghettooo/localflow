"""
LocalFlow - Folder Watcher
Monitor folders and auto-rename new files
"""
import time
from pathlib import Path
from typing import Optional, Callable
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent
from .renamer import FileRenamer
from .license import LicenseManager
from .history import HistoryManager


class RenameHandler(FileSystemEventHandler):
    """Handle file creation events for auto-rename"""
    
    # Ignore these file extensions
    IGNORE_EXTENSIONS = {
        '.tmp', '.temp', '.crdownload', '.part', '.download',
        '.~lock', '.swp', '.swo', '.swn'
    }
    
    def __init__(self, pattern: str, renamer: FileRenamer, 
                 callback: Optional[Callable] = None):
        super().__init__()
        self.pattern = pattern
        self.renamer = renamer
        self.callback = callback
        self.counter = 1
        self.files_renamed_count = 0  # Track renamed files for license limit
    
    def _wait_for_file_ready(self, file_path: Path, timeout: int = 10) -> bool:
        """
        Wait until file is fully written (stable size)
        
        Args:
            file_path: Path to file to check
            timeout: Maximum seconds to wait
            
        Returns:
            True if file is ready, False otherwise
        """
        if not file_path.exists():
            return False
        
        prev_size = -1
        stable_count = 0
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                current_size = file_path.stat().st_size
                if current_size == prev_size and current_size > 0:
                    stable_count += 1
                    if stable_count >= 3:  # 3 checks @ 0.2s = stable
                        return True
                else:
                    stable_count = 0
                prev_size = current_size
                time.sleep(0.2)
            except:
                return False
        
        return False
    
    def on_created(self, event):
        """Handle file creation event"""
        if event.is_directory:
            return
        
        if isinstance(event, FileCreatedEvent):
            file_path = Path(event.src_path)
            
            # Ignore temporary files
            if file_path.suffix.lower() in self.IGNORE_EXTENSIONS:
                return
            
            # Wait until file is fully written
            if not self._wait_for_file_ready(file_path):
                if self.callback:
                    self.callback(f"Skipped (not ready): {file_path.name}")
                return
            
            # Check license limit
            limits = self.renamer.license_manager.get_limits()
            rename_limit = limits["rename_limit"]
            
            if rename_limit and self.files_renamed_count >= rename_limit:
                if self.callback:
                    self.callback(f"⚠️ FREE limit reached ({rename_limit} files). Upgrade to PRO.")
                return
            
            try:
                # Generate new name
                new_name = self.renamer.parse_pattern(
                    self.pattern,
                    file_path.name,
                    self.counter
                )
                new_path = file_path.parent / new_name
                
                # Rename if different
                if new_path != file_path and not new_path.exists():
                    file_path.rename(new_path)
                    
                    # Save to history
                    self.renamer.history_manager.add_operation(
                        "watch_rename",
                        [{
                            "old_path": str(file_path),
                            "new_path": str(new_path)
                        }]
                    )
                    
                    self.counter += 1
                    self.files_renamed_count += 1  # Increment renamed count
                    
                    # Callback for logging
                    if self.callback:
                        self.callback(f"Renamed: {file_path.name} -> {new_name}")
            
            except Exception as e:
                if self.callback:
                    self.callback(f"Error renaming {file_path.name}: {e}")


class FolderWatcher:
    """Watch folder and auto-rename new files"""
    
    def __init__(self, license_manager: Optional[LicenseManager] = None,
                 history_manager: Optional[HistoryManager] = None):
        self.license_manager = license_manager or LicenseManager()
        self.history_manager = history_manager or HistoryManager()
        self.renamer = FileRenamer(self.license_manager, self.history_manager)
        self.observer: Optional[Observer] = None
        self.is_watching = False
    
    def start_watching(self, folder: str, pattern: str, 
                      callback: Optional[Callable] = None) -> bool:
        """
        Start watching folder
        
        Args:
            folder: Folder path to watch
            pattern: Rename pattern
            callback: Optional callback for logging events
        
        Returns:
            True if started successfully
        """
        folder_path = Path(folder)
        if not folder_path.exists() or not folder_path.is_dir():
            if callback:
                callback(f"Invalid folder: {folder}")
            return False
        
        try:
            # Create event handler
            event_handler = RenameHandler(pattern, self.renamer, callback)
            
            # Create observer
            self.observer = Observer()
            self.observer.schedule(event_handler, str(folder_path), recursive=False)
            self.observer.start()
            
            self.is_watching = True
            
            if callback:
                callback(f"Watching folder: {folder}")
                callback(f"Pattern: {pattern}")
            
            return True
        
        except Exception as e:
            if callback:
                callback(f"Error starting watcher: {e}")
            return False
    
    def stop_watching(self, callback: Optional[Callable] = None):
        """Stop watching folder"""
        if self.observer and self.is_watching:
            self.observer.stop()
            self.observer.join()
            self.is_watching = False
            
            if callback:
                callback("Watcher stopped")
    
    def is_active(self) -> bool:
        """Check if watcher is active"""
        return self.is_watching
