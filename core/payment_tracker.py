"""
LocalFlow - Payment Tracking System
Manages payment records, license key generation, and delivery
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Tuple


class PaymentTracker:
    """Track payments and license key generation"""
    
    def __init__(self, db_path: str = "payments.db"):
        self.db_path = Path(db_path)
        self._init_database()
    
    def _init_database(self):
        """Initialize payment tracking database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create payments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_id TEXT UNIQUE,
                machine_id TEXT NOT NULL,
                amount REAL,
                currency TEXT DEFAULT 'USD',
                payer_email TEXT,
                payer_name TEXT,
                payment_platform TEXT DEFAULT 'kofi',
                payment_date TIMESTAMP,
                license_key TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processed_at TIMESTAMP,
                notes TEXT
            )
        """)
        
        # Create index for faster lookups
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_machine_id 
            ON payments(machine_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_transaction_id 
            ON payments(transaction_id)
        """)
        
        conn.commit()
        conn.close()
    
    def add_payment(
        self,
        machine_id: str,
        transaction_id: str,
        amount: float = 0.0,
        payer_email: str = "",
        payer_name: str = "",
        payment_platform: str = "kofi",
        notes: str = ""
    ) -> Tuple[bool, str]:
        """Add new payment record"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if transaction already exists
            cursor.execute(
                "SELECT id FROM payments WHERE transaction_id = ?",
                (transaction_id,)
            )
            
            if cursor.fetchone():
                conn.close()
                return False, "Transaction already exists"
            
            # Insert payment
            cursor.execute("""
                INSERT INTO payments 
                (transaction_id, machine_id, amount, payer_email, 
                 payer_name, payment_platform, payment_date, notes, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending')
            """, (
                transaction_id,
                machine_id,
                amount,
                payer_email,
                payer_name,
                payment_platform,
                datetime.now().isoformat(),
                notes
            ))
            
            conn.commit()
            conn.close()
            
            return True, "Payment added successfully"
        
        except Exception as e:
            return False, f"Error adding payment: {str(e)}"
    
    def verify_payment(
        self,
        transaction_id: str,
        license_key: str
    ) -> Tuple[bool, str]:
        """Mark payment as verified and store license key"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE payments 
                SET status = 'verified',
                    license_key = ?,
                    processed_at = ?
                WHERE transaction_id = ?
            """, (license_key, datetime.now().isoformat(), transaction_id))
            
            if cursor.rowcount == 0:
                conn.close()
                return False, "Transaction not found"
            
            conn.commit()
            conn.close()
            
            return True, "Payment verified"
        
        except Exception as e:
            return False, f"Error verifying payment: {str(e)}"
    
    def get_payment_by_transaction(
        self,
        transaction_id: str
    ) -> Optional[Dict]:
        """Get payment record by transaction ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT * FROM payments WHERE transaction_id = ?",
                (transaction_id,)
            )
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return dict(row)
            return None
        
        except Exception as e:
            print(f"Error getting payment: {e}")
            return None
    
    def get_payment_by_machine_id(
        self,
        machine_id: str
    ) -> Optional[Dict]:
        """Get verified payment for a machine ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM payments 
                WHERE machine_id = ? AND status = 'verified'
                ORDER BY processed_at DESC
                LIMIT 1
            """, (machine_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return dict(row)
            return None
        
        except Exception as e:
            print(f"Error getting payment: {e}")
            return None
    
    def get_pending_payments(self) -> List[Dict]:
        """Get all pending payments"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM payments 
                WHERE status = 'pending'
                ORDER BY created_at DESC
            """)
            
            rows = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in rows]
        
        except Exception as e:
            print(f"Error getting pending payments: {e}")
            return []
    
    def get_all_payments(
        self,
        limit: int = 100
    ) -> List[Dict]:
        """Get all payment records"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM payments 
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in rows]
        
        except Exception as e:
            print(f"Error getting payments: {e}")
            return []
    
    def get_statistics(self) -> Dict:
        """Get payment statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Total payments
            cursor.execute("SELECT COUNT(*) FROM payments")
            total = cursor.fetchone()[0]
            
            # Verified payments
            cursor.execute(
                "SELECT COUNT(*) FROM payments WHERE status = 'verified'"
            )
            verified = cursor.fetchone()[0]
            
            # Pending payments
            cursor.execute(
                "SELECT COUNT(*) FROM payments WHERE status = 'pending'"
            )
            pending = cursor.fetchone()[0]
            
            # Total revenue
            cursor.execute(
                "SELECT SUM(amount) FROM payments WHERE status = 'verified'"
            )
            revenue = cursor.fetchone()[0] or 0.0
            
            conn.close()
            
            return {
                "total_payments": total,
                "verified_payments": verified,
                "pending_payments": pending,
                "total_revenue": revenue
            }
        
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {
                "total_payments": 0,
                "verified_payments": 0,
                "pending_payments": 0,
                "total_revenue": 0.0
            }
