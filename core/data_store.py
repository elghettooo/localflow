"""
LocalFlow - Data Storage Layer
SQLite-based local storage for data entries
"""
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from .license import LicenseManager


class DataStore:
    """Manages SQLite storage for data entries"""
    
    def __init__(self, db_file: str = "data.db", 
                 license_manager: Optional[LicenseManager] = None):
        self.db_file = Path(db_file)
        self.license_manager = license_manager or LicenseManager()
        self._init_database()
    
    def _init_database(self):
        """Initialize database and create tables if not exist"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        # Create entries table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        
        # Create indexes for performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_date ON entries(date)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_category ON entries(category)
        """)
        
        conn.commit()
        conn.close()
    
    def add_entry(self, date: str, description: str, category: str, 
                  amount: float) -> Tuple[bool, str, Optional[int]]:
        """
        Add new entry to database
        
        Returns:
            Tuple of (success, message, entry_id)
        """
        # Check license limits
        limits = self.license_manager.get_limits()
        entry_limit = limits.get("data_entry_limit")
        
        if entry_limit is not None:
            current_count = self.get_entry_count()
            if current_count >= entry_limit:
                return False, f"FREE limit reached ({entry_limit} entries). Upgrade to PRO.", None
        
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            now = datetime.now().isoformat()
            
            cursor.execute("""
                INSERT INTO entries (date, description, category, amount, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (date, description, category, amount, now, now))
            
            entry_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return True, "Entry added successfully", entry_id
        
        except Exception as e:
            return False, f"Error adding entry: {e}", None
    
    def get_entries(self, limit: Optional[int] = None, offset: int = 0,
                   filter_category: Optional[str] = None,
                   filter_date_from: Optional[str] = None,
                   filter_date_to: Optional[str] = None,
                   order_by: str = "date",
                   order_desc: bool = True) -> List[Dict]:
        """
        Get entries from database with optional filters
        
        Returns:
            List of entry dictionaries
        """
        try:
            conn = sqlite3.connect(self.db_file)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Build query
            query = "SELECT * FROM entries WHERE 1=1"
            params = []
            
            if filter_category:
                query += " AND category = ?"
                params.append(filter_category)
            
            if filter_date_from:
                query += " AND date >= ?"
                params.append(filter_date_from)
            
            if filter_date_to:
                query += " AND date <= ?"
                params.append(filter_date_to)
            
            # Order
            order_direction = "DESC" if order_desc else "ASC"
            query += f" ORDER BY {order_by} {order_direction}"
            
            # Limit and offset
            if limit:
                query += " LIMIT ? OFFSET ?"
                params.extend([limit, offset])
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            entries = []
            for row in rows:
                entries.append({
                    "id": row["id"],
                    "date": row["date"],
                    "description": row["description"],
                    "category": row["category"],
                    "amount": row["amount"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                })
            
            conn.close()
            return entries
        
        except Exception as e:
            print(f"Error getting entries: {e}")
            return []
    
    def get_entry_by_id(self, entry_id: int) -> Optional[Dict]:
        """Get single entry by ID"""
        try:
            conn = sqlite3.connect(self.db_file)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM entries WHERE id = ?", (entry_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    "id": row["id"],
                    "date": row["date"],
                    "description": row["description"],
                    "category": row["category"],
                    "amount": row["amount"],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
            return None
        
        except Exception as e:
            print(f"Error getting entry: {e}")
            return None
    
    def update_entry(self, entry_id: int, date: Optional[str] = None,
                    description: Optional[str] = None,
                    category: Optional[str] = None,
                    amount: Optional[float] = None) -> Tuple[bool, str]:
        """
        Update existing entry
        
        Returns:
            Tuple of (success, message)
        """
        try:
            # Get existing entry
            entry = self.get_entry_by_id(entry_id)
            if not entry:
                return False, "Entry not found"
            
            # Update only provided fields
            new_date = date if date is not None else entry["date"]
            new_desc = description if description is not None else entry["description"]
            new_cat = category if category is not None else entry["category"]
            new_amt = amount if amount is not None else entry["amount"]
            
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE entries 
                SET date = ?, description = ?, category = ?, amount = ?, updated_at = ?
                WHERE id = ?
            """, (new_date, new_desc, new_cat, new_amt, datetime.now().isoformat(), entry_id))
            
            conn.commit()
            conn.close()
            
            return True, "Entry updated successfully"
        
        except Exception as e:
            return False, f"Error updating entry: {e}"
    
    def delete_entry(self, entry_id: int) -> Tuple[bool, str]:
        """
        Delete entry by ID
        
        Returns:
            Tuple of (success, message)
        """
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
            
            if cursor.rowcount == 0:
                conn.close()
                return False, "Entry not found"
            
            conn.commit()
            conn.close()
            
            return True, "Entry deleted successfully"
        
        except Exception as e:
            return False, f"Error deleting entry: {e}"
    
    def get_entry_count(self, filter_category: Optional[str] = None) -> int:
        """Get total number of entries"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            if filter_category:
                cursor.execute("SELECT COUNT(*) FROM entries WHERE category = ?", 
                             (filter_category,))
            else:
                cursor.execute("SELECT COUNT(*) FROM entries")
            
            count = cursor.fetchone()[0]
            conn.close()
            
            return count
        
        except Exception as e:
            print(f"Error getting count: {e}")
            return 0
    
    def get_categories(self) -> List[str]:
        """Get list of unique categories"""
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute("SELECT DISTINCT category FROM entries ORDER BY category")
            categories = [row[0] for row in cursor.fetchall()]
            
            conn.close()
            return categories
        
        except Exception as e:
            print(f"Error getting categories: {e}")
            return []
    
    def clear_all(self) -> Tuple[bool, str]:
        """
        Delete all entries (use with caution)
        
        Returns:
            Tuple of (success, message)
        """
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM entries")
            count = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            return True, f"Deleted {count} entries"
        
        except Exception as e:
            return False, f"Error clearing entries: {e}"
    
    def check_duplicate(self, date: str, description: str, amount: float) -> bool:
        """
        Check if entry with same date, description, and amount exists
        
        Returns:
            True if duplicate exists
        """
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT COUNT(*) FROM entries 
                WHERE date = ? AND description = ? AND amount = ?
            """, (date, description, amount))
            
            count = cursor.fetchone()[0]
            conn.close()
            
            return count > 0
        
        except Exception as e:
            print(f"Error checking duplicate: {e}")
            return False
