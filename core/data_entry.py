"""
LocalFlow - Data Entry Logic
Business logic for data entry validation and processing
"""
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from .data_store import DataStore
from .license import LicenseManager


class DataEntry:
    """Handles data entry validation and business logic"""
    
    # Predefined categories
    DEFAULT_CATEGORIES = [
        "Income",
        "Expense",
        "Investment",
        "Savings",
        "Other"
    ]
    
    def __init__(self, data_store: Optional[DataStore] = None,
                 license_manager: Optional[LicenseManager] = None):
        self.license_manager = license_manager or LicenseManager()
        self.data_store = data_store or DataStore(license_manager=self.license_manager)
    
    def validate_entry(self, date: str, description: str, category: str, 
                      amount: float) -> Tuple[bool, str]:
        """
        Validate entry data
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Validate date format
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD"
        
        # Validate description
        if not description or not description.strip():
            return False, "Description cannot be empty"
        
        if len(description) > 200:
            return False, "Description too long (max 200 characters)"
        
        # Validate category
        if not category or not category.strip():
            return False, "Category cannot be empty"
        
        if len(category) > 50:
            return False, "Category too long (max 50 characters)"
        
        # Validate amount
        try:
            amount_float = float(amount)
            if amount_float == 0:
                return False, "Amount cannot be zero"
        except (ValueError, TypeError):
            return False, "Invalid amount. Must be a number"
        
        return True, ""
    
    def add_entry(self, date: str, description: str, category: str, 
                  amount: float, check_duplicate: bool = True) -> Tuple[bool, str, Optional[int]]:
        """
        Add new entry with validation
        
        Returns:
            Tuple of (success, message, entry_id)
        """
        # Validate input
        is_valid, error_msg = self.validate_entry(date, description, category, amount)
        if not is_valid:
            return False, error_msg, None
        
        # Check for duplicates if requested
        if check_duplicate:
            if self.data_store.check_duplicate(date, description.strip(), amount):
                return False, "Duplicate entry detected (same date, description, and amount)", None
        
        # Add to database
        return self.data_store.add_entry(
            date=date,
            description=description.strip(),
            category=category.strip(),
            amount=amount
        )
    
    def update_entry(self, entry_id: int, date: Optional[str] = None,
                    description: Optional[str] = None,
                    category: Optional[str] = None,
                    amount: Optional[float] = None) -> Tuple[bool, str]:
        """
        Update existing entry with validation
        
        Returns:
            Tuple of (success, message)
        """
        # Get existing entry for validation
        existing = self.data_store.get_entry_by_id(entry_id)
        if not existing:
            return False, "Entry not found"
        
        # Use existing values if not provided
        final_date = date if date is not None else existing["date"]
        final_desc = description if description is not None else existing["description"]
        final_cat = category if category is not None else existing["category"]
        final_amt = amount if amount is not None else existing["amount"]
        
        # Validate
        is_valid, error_msg = self.validate_entry(final_date, final_desc, final_cat, final_amt)
        if not is_valid:
            return False, error_msg
        
        # Update
        return self.data_store.update_entry(
            entry_id=entry_id,
            date=final_date,
            description=final_desc.strip(),
            category=final_cat.strip(),
            amount=final_amt
        )
    
    def delete_entry(self, entry_id: int) -> Tuple[bool, str]:
        """Delete entry by ID"""
        return self.data_store.delete_entry(entry_id)
    
    def get_entries(self, **kwargs) -> List[Dict]:
        """Get entries with filters (pass-through to data_store)"""
        return self.data_store.get_entries(**kwargs)
    
    def get_entry_by_id(self, entry_id: int) -> Optional[Dict]:
        """Get single entry by ID"""
        return self.data_store.get_entry_by_id(entry_id)
    
    def get_categories(self, include_custom: bool = True) -> List[str]:
        """
        Get list of categories
        
        Args:
            include_custom: If True, include categories from database
        
        Returns:
            List of category names
        """
        categories = self.DEFAULT_CATEGORIES.copy()
        
        if include_custom:
            # Get custom categories from database
            db_categories = self.data_store.get_categories()
            for cat in db_categories:
                if cat not in categories:
                    categories.append(cat)
        
        return sorted(categories)
    
    def get_statistics(self, date_from: Optional[str] = None,
                      date_to: Optional[str] = None) -> Dict:
        """
        Calculate statistics for entries
        
        Returns:
            Dictionary with statistics
        """
        entries = self.data_store.get_entries(
            filter_date_from=date_from,
            filter_date_to=date_to
        )
        
        if not entries:
            return {
                "total_entries": 0,
                "total_amount": 0.0,
                "by_category": {},
                "date_range": None
            }
        
        # Calculate totals
        total_amount = sum(e["amount"] for e in entries)
        
        # Group by category
        by_category = {}
        for entry in entries:
            cat = entry["category"]
            if cat not in by_category:
                by_category[cat] = {
                    "count": 0,
                    "total": 0.0
                }
            by_category[cat]["count"] += 1
            by_category[cat]["total"] += entry["amount"]
        
        # Get date range
        dates = [e["date"] for e in entries]
        date_range = {
            "from": min(dates),
            "to": max(dates)
        }
        
        return {
            "total_entries": len(entries),
            "total_amount": total_amount,
            "by_category": by_category,
            "date_range": date_range
        }
    
    def get_entry_count(self) -> int:
        """Get total number of entries"""
        return self.data_store.get_entry_count()
    
    def get_license_info(self) -> Dict:
        """Get license information for UI display"""
        limits = self.license_manager.get_limits()
        current_count = self.get_entry_count()
        entry_limit = limits.get("data_entry_limit")
        
        if entry_limit is None:
            remaining = "Unlimited"
            percentage = 0
        else:
            remaining = max(0, entry_limit - current_count)
            percentage = int((current_count / entry_limit) * 100) if entry_limit > 0 else 0
        
        return {
            "license_type": self.license_manager.get_license_type(),
            "current_count": current_count,
            "limit": entry_limit if entry_limit else "Unlimited",
            "remaining": remaining,
            "percentage": percentage,
            "is_pro": self.license_manager.is_pro()
        }
