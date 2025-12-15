"""
LocalFlow - QTableView Model
Table model for preview display in GUI
"""
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex
from PySide6.QtGui import QColor
from typing import List, Dict, Any


class PreviewTableModel(QAbstractTableModel):
    """Table model for rename preview"""
    
    def __init__(self, data: List[Dict[str, str]] = None):
        super().__init__()
        self._data = data or []
        self._headers = ["Original Name", "New Name", "Status"]
    
    def rowCount(self, parent=QModelIndex()):
        return len(self._data)
    
    def columnCount(self, parent=QModelIndex()):
        return len(self._headers)
    
    def data(self, index: QModelIndex, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        
        row = index.row()
        col = index.column()
        
        if row >= len(self._data):
            return None
        
        item = self._data[row]
        
        # Display role
        if role == Qt.DisplayRole:
            if col == 0:
                return item.get("old_name", "")
            elif col == 1:
                return item.get("new_name", "")
            elif col == 2:
                return item.get("status", "").upper()
        
        # Background color role
        elif role == Qt.BackgroundRole:
            status = item.get("status", "ok")
            if col == 2:
                if status == "ok":
                    return QColor(144, 238, 144)  # Light green
                elif status == "collision":
                    return QColor(255, 182, 193)  # Light red
                elif status == "exists":
                    return QColor(255, 255, 153)  # Light yellow
        
        # Text alignment
        elif role == Qt.TextAlignmentRole:
            return Qt.AlignCenter
        
        return None
    
    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            if section < len(self._headers):
                return self._headers[section]
        return None
    
    def update_data(self, data: List[Dict[str, str]]):
        """Update table data"""
        self.beginResetModel()
        self._data = data
        self.endResetModel()
    
    def clear(self):
        """Clear all data"""
        self.beginResetModel()
        self._data = []
        self.endResetModel()
