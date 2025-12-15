"""
LocalFlow - Data Sync Module
Import/export functionality for manual data synchronization
"""
import csv
import json
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from .data_store import DataStore
from .data_entry import DataEntry
from .license import LicenseManager


class DataSync:
    """Handles import/export of data entries"""
    
    def __init__(self, data_entry: Optional[DataEntry] = None,
                 license_manager: Optional[LicenseManager] = None):
        self.license_manager = license_manager or LicenseManager()
        self.data_entry = data_entry or DataEntry(license_manager=self.license_manager)
    
    def export_to_csv(self, filepath: str, 
                     date_from: Optional[str] = None,
                     date_to: Optional[str] = None) -> Tuple[bool, str]:
        """
        Export entries to CSV file
        
        Returns:
            Tuple of (success, message)
        """
        try:
            # Check license limits
            limits = self.license_manager.get_limits()
            export_limit = limits.get("data_export_limit")
            
            # Get entries
            entries = self.data_entry.get_entries(
                filter_date_from=date_from,
                filter_date_to=date_to,
                order_by="date",
                order_desc=False
            )
            
            if not entries:
                return False, "No entries to export"
            
            # Apply export limit for FREE users
            if export_limit and len(entries) > export_limit:
                entries = entries[:export_limit]
                limited_msg = f" (limited to {export_limit} entries - upgrade to PRO for unlimited)"
            else:
                limited_msg = ""
            
            # Write CSV
            output_path = Path(filepath)
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    'id', 'date', 'description', 'category', 'amount'
                ])
                writer.writeheader()
                
                for entry in entries:
                    writer.writerow({
                        'id': entry['id'],
                        'date': entry['date'],
                        'description': entry['description'],
                        'category': entry['category'],
                        'amount': entry['amount']
                    })
            
            return True, f"Exported {len(entries)} entries to {output_path.name}{limited_msg}"
        
        except Exception as e:
            return False, f"Export failed: {e}"
    
    def export_to_json(self, filepath: str,
                      date_from: Optional[str] = None,
                      date_to: Optional[str] = None) -> Tuple[bool, str]:
        """
        Export entries to JSON file
        
        Returns:
            Tuple of (success, message)
        """
        try:
            # Check license limits
            limits = self.license_manager.get_limits()
            export_limit = limits.get("data_export_limit")
            
            # Get entries
            entries = self.data_entry.get_entries(
                filter_date_from=date_from,
                filter_date_to=date_to,
                order_by="date",
                order_desc=False
            )
            
            if not entries:
                return False, "No entries to export"
            
            # Apply export limit for FREE users
            if export_limit and len(entries) > export_limit:
                entries = entries[:export_limit]
                limited_msg = f" (limited to {export_limit} entries - upgrade to PRO for unlimited)"
            else:
                limited_msg = ""
            
            # Prepare export data with metadata
            export_data = {
                "metadata": {
                    "exported_at": datetime.now().isoformat(),
                    "version": "1.0",
                    "source": "LocalFlow",
                    "entry_count": len(entries)
                },
                "entries": entries
            }
            
            # Write JSON
            output_path = Path(filepath)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            return True, f"Exported {len(entries)} entries to {output_path.name}{limited_msg}"
        
        except Exception as e:
            return False, f"Export failed: {e}"
    
    def import_from_csv(self, filepath: str, 
                       skip_duplicates: bool = True) -> Tuple[bool, str, int]:
        """
        Import entries from CSV file
        
        Returns:
            Tuple of (success, message, imported_count)
        """
        try:
            # Check license limits
            limits = self.license_manager.get_limits()
            import_limit = limits.get("data_import_limit")
            
            # Read CSV
            input_path = Path(filepath)
            if not input_path.exists():
                return False, "File not found", 0
            
            entries_to_import = []
            with open(input_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    # Validate required fields
                    if not all(k in row for k in ['date', 'description', 'category', 'amount']):
                        return False, "Invalid CSV format (missing required columns)", 0
                    
                    entries_to_import.append({
                        'date': row['date'],
                        'description': row['description'],
                        'category': row['category'],
                        'amount': float(row['amount'])
                    })
            
            if not entries_to_import:
                return False, "No entries found in file", 0
            
            # Apply import limit for FREE users
            if import_limit and len(entries_to_import) > import_limit:
                entries_to_import = entries_to_import[:import_limit]
                limited_msg = f" (limited to {import_limit} - upgrade to PRO for unlimited)"
            else:
                limited_msg = ""
            
            # Import entries
            imported_count = 0
            skipped_count = 0
            errors = []
            
            for entry in entries_to_import:
                success, message, entry_id = self.data_entry.add_entry(
                    date=entry['date'],
                    description=entry['description'],
                    category=entry['category'],
                    amount=entry['amount'],
                    check_duplicate=skip_duplicates
                )
                
                if success:
                    imported_count += 1
                elif "Duplicate" in message:
                    skipped_count += 1
                else:
                    errors.append(message)
            
            # Build result message
            result_parts = [f"Imported {imported_count} entries"]
            if skipped_count > 0:
                result_parts.append(f"{skipped_count} duplicates skipped")
            if errors:
                result_parts.append(f"{len(errors)} errors")
            
            result_msg = ", ".join(result_parts) + limited_msg
            
            return True, result_msg, imported_count
        
        except Exception as e:
            return False, f"Import failed: {e}", 0
    
    def import_from_json(self, filepath: str,
                        skip_duplicates: bool = True) -> Tuple[bool, str, int]:
        """
        Import entries from JSON file
        
        Returns:
            Tuple of (success, message, imported_count)
        """
        try:
            # Check license limits
            limits = self.license_manager.get_limits()
            import_limit = limits.get("data_import_limit")
            
            # Read JSON
            input_path = Path(filepath)
            if not input_path.exists():
                return False, "File not found", 0
            
            with open(input_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Extract entries (support both formats: with/without metadata)
            if isinstance(data, dict) and "entries" in data:
                entries_to_import = data["entries"]
            elif isinstance(data, list):
                entries_to_import = data
            else:
                return False, "Invalid JSON format", 0
            
            if not entries_to_import:
                return False, "No entries found in file", 0
            
            # Apply import limit for FREE users
            if import_limit and len(entries_to_import) > import_limit:
                entries_to_import = entries_to_import[:import_limit]
                limited_msg = f" (limited to {import_limit} - upgrade to PRO for unlimited)"
            else:
                limited_msg = ""
            
            # Import entries
            imported_count = 0
            skipped_count = 0
            errors = []
            
            for entry in entries_to_import:
                # Validate required fields
                if not all(k in entry for k in ['date', 'description', 'category', 'amount']):
                    errors.append("Missing required fields")
                    continue
                
                success, message, entry_id = self.data_entry.add_entry(
                    date=entry['date'],
                    description=entry['description'],
                    category=entry['category'],
                    amount=float(entry['amount']),
                    check_duplicate=skip_duplicates
                )
                
                if success:
                    imported_count += 1
                elif "Duplicate" in message:
                    skipped_count += 1
                else:
                    errors.append(message)
            
            # Build result message
            result_parts = [f"Imported {imported_count} entries"]
            if skipped_count > 0:
                result_parts.append(f"{skipped_count} duplicates skipped")
            if errors:
                result_parts.append(f"{len(errors)} errors")
            
            result_msg = ", ".join(result_parts) + limited_msg
            
            return True, result_msg, imported_count
        
        except Exception as e:
            return False, f"Import failed: {e}", 0
    
    def validate_import_file(self, filepath: str) -> Tuple[bool, str, int]:
        """
        Validate import file without importing
        
        Returns:
            Tuple of (is_valid, message, entry_count)
        """
        try:
            input_path = Path(filepath)
            if not input_path.exists():
                return False, "File not found", 0
            
            # Detect format
            if input_path.suffix.lower() == '.csv':
                with open(input_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    entries = list(reader)
                    
                    if not entries:
                        return False, "No entries found", 0
                    
                    # Check required columns
                    required = {'date', 'description', 'category', 'amount'}
                    if not required.issubset(set(entries[0].keys())):
                        return False, "Missing required columns", 0
                    
                    return True, f"Valid CSV with {len(entries)} entries", len(entries)
            
            elif input_path.suffix.lower() == '.json':
                with open(input_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Extract entries
                if isinstance(data, dict) and "entries" in data:
                    entries = data["entries"]
                elif isinstance(data, list):
                    entries = data
                else:
                    return False, "Invalid JSON format", 0
                
                if not entries:
                    return False, "No entries found", 0
                
                return True, f"Valid JSON with {len(entries)} entries", len(entries)
            
            else:
                return False, "Unsupported file format (use .csv or .json)", 0
        
        except Exception as e:
            return False, f"Validation failed: {e}", 0
