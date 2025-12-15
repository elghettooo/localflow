"""
LocalFlow - Data Entry Tab
GUI tab for data entry and management
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QLineEdit, QComboBox, QDoubleSpinBox, QPushButton, QTableWidget,
    QTableWidgetItem, QMessageBox, QFileDialog, QLabel, QHeaderView
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from datetime import datetime
from typing import Optional
from core.data_entry import DataEntry
from core.sync import DataSync
from core.license import LicenseManager


class DataTab(QWidget):
    """Data entry and management tab"""
    
    def __init__(self, license_manager: Optional[LicenseManager] = None):
        super().__init__()
        
        self.license_manager = license_manager or LicenseManager()
        self.data_entry = DataEntry(license_manager=self.license_manager)
        self.data_sync = DataSync(data_entry=self.data_entry, license_manager=self.license_manager)
        
        self.init_ui()
        self.refresh_table()
        self.update_status()
    
    def init_ui(self):
        """Initialize user interface"""
        layout = QVBoxLayout()
        
        # Entry form group
        form_group = QGroupBox("📝 Quick Entry")
        form_layout = QFormLayout()
        
        # Date input
        self.date_input = QLineEdit()
        self.date_input.setPlaceholderText("e.g., 2024-12-15")
        self.date_input.setText(datetime.now().strftime("%Y-%m-%d"))
        self.date_input.setToolTip("Entry date in YYYY-MM-DD format")
        form_layout.addRow("Date:", self.date_input)
        
        # Description input
        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText("What is this entry for? (e.g., Office supplies)")
        self.description_input.setToolTip("Brief description of this entry")
        form_layout.addRow("Description:", self.description_input)
        
        # Category combo
        self.category_combo = QComboBox()
        self.category_combo.setEditable(True)
        self.category_combo.addItems(self.data_entry.get_categories())
        self.category_combo.setToolTip("Select existing category or type a new one")
        form_layout.addRow("Category:", self.category_combo)
        
        # Amount input
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(-999999999.99, 999999999.99)
        self.amount_input.setDecimals(2)
        self.amount_input.setValue(0.00)
        self.amount_input.setToolTip("Positive for income, negative for expense")
        form_layout.addRow("Amount:", self.amount_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.add_button = QPushButton("✓ Save Entry")
        self.add_button.setToolTip("Add this entry to your data")
        self.add_button.clicked.connect(self.add_entry)
        self.add_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 5px 15px; }")
        button_layout.addWidget(self.add_button)
        
        self.clear_button = QPushButton("↺ Reset Form")
        self.clear_button.setToolTip("Clear all fields and start fresh")
        self.clear_button.clicked.connect(self.clear_form)
        button_layout.addWidget(self.clear_button)
        
        button_layout.addStretch()
        
        form_layout.addRow(button_layout)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Table group
        table_group = QGroupBox("📋 Your Data Entries")
        table_layout = QVBoxLayout()
        
        # Table widget
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Date", "Description", "Category", "Amount"])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        table_layout.addWidget(self.table)
        
        # Table action buttons
        table_button_layout = QHBoxLayout()
        
        self.edit_button = QPushButton("✏️ Edit")
        self.edit_button.setToolTip("Edit the selected entry")
        self.edit_button.clicked.connect(self.edit_entry)
        self.edit_button.setEnabled(False)
        table_button_layout.addWidget(self.edit_button)
        
        self.delete_button = QPushButton("🗑️ Delete")
        self.delete_button.setToolTip("Delete the selected entry")
        self.delete_button.clicked.connect(self.delete_entry)
        self.delete_button.setEnabled(False)
        table_button_layout.addWidget(self.delete_button)
        
        table_button_layout.addStretch()
        
        self.export_csv_button = QPushButton("📤 Export CSV")
        self.export_csv_button.setToolTip("Export data to Excel-compatible CSV file")
        self.export_csv_button.clicked.connect(lambda: self.export_data("csv"))
        table_button_layout.addWidget(self.export_csv_button)
        
        self.export_json_button = QPushButton("📤 Export JSON")
        self.export_json_button.setToolTip("Export data to JSON file with metadata")
        self.export_json_button.clicked.connect(lambda: self.export_data("json"))
        table_button_layout.addWidget(self.export_json_button)
        
        self.import_button = QPushButton("📥 Import")
        self.import_button.setToolTip("Import data from CSV or JSON file")
        self.import_button.clicked.connect(self.import_data)
        table_button_layout.addWidget(self.import_button)
        
        table_layout.addLayout(table_button_layout)
        table_group.setLayout(table_layout)
        layout.addWidget(table_group)
        
        # Status bar
        self.status_label = QLabel()
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
    
    def clear_form(self):
        """Clear input form"""
        self.date_input.setText(datetime.now().strftime("%Y-%m-%d"))
        self.description_input.clear()
        self.category_combo.setCurrentIndex(0)
        self.amount_input.setValue(0.00)
        self.description_input.setFocus()
    
    def add_entry(self):
        """Add new entry"""
        date = self.date_input.text().strip()
        description = self.description_input.text().strip()
        category = self.category_combo.currentText().strip()
        amount = self.amount_input.value()
        
        # Validate
        if not date:
            QMessageBox.warning(self, "Missing Date", "Please enter a date (e.g., 2024-12-15)")
            self.date_input.setFocus()
            return
        
        if not description:
            QMessageBox.warning(self, "Missing Description", "Please enter a description for this entry")
            self.description_input.setFocus()
            return
        
        if not category:
            QMessageBox.warning(self, "Missing Category", "Please select or enter a category")
            self.category_combo.setFocus()
            return
        
        if amount == 0:
            reply = QMessageBox.question(
                self, "Zero Amount?",
                "The amount is zero. This is unusual.\n\nDo you want to continue?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.No:
                self.amount_input.setFocus()
                return
        
        # Add entry
        success, message, entry_id = self.data_entry.add_entry(
            date=date,
            description=description,
            category=category,
            amount=amount
        )
        
        if success:
            QMessageBox.information(self, "✓ Entry Saved", f"Entry added successfully!\n\n{description}")
            self.clear_form()
            self.refresh_table()
            self.update_status()
            
            # Update category list if new category
            if category not in [self.category_combo.itemText(i) for i in range(self.category_combo.count())]:
                self.category_combo.addItem(category)
        else:
            QMessageBox.warning(self, "Cannot Add Entry", message)
    
    def refresh_table(self):
        """Refresh table with current entries"""
        entries = self.data_entry.get_entries(order_by="date", order_desc=True)
        
        self.table.setRowCount(len(entries))
        
        for row, entry in enumerate(entries):
            self.table.setItem(row, 0, QTableWidgetItem(str(entry["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(entry["date"]))
            self.table.setItem(row, 2, QTableWidgetItem(entry["description"]))
            self.table.setItem(row, 3, QTableWidgetItem(entry["category"]))
            
            amount_item = QTableWidgetItem(f"{entry['amount']:.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            # Color code amounts (green for positive, red for negative)
            if entry["amount"] > 0:
                amount_item.setForeground(QColor(0, 128, 0))
            elif entry["amount"] < 0:
                amount_item.setForeground(QColor(200, 0, 0))
            
            self.table.setItem(row, 4, amount_item)
    
    def on_selection_changed(self):
        """Handle table selection change"""
        selected = len(self.table.selectedItems()) > 0
        self.edit_button.setEnabled(selected)
        self.delete_button.setEnabled(selected)
    
    def edit_entry(self):
        """Edit selected entry"""
        selected_row = self.table.currentRow()
        if selected_row < 0:
            return
        
        entry_id = int(self.table.item(selected_row, 0).text())
        entry = self.data_entry.get_entry_by_id(entry_id)
        
        if not entry:
            QMessageBox.warning(self, "Entry Not Found", "The selected entry could not be found. It may have been deleted.")
            self.refresh_table()
            return
        
        # Populate form
        self.date_input.setText(entry["date"])
        self.description_input.setText(entry["description"])
        
        # Set category
        index = self.category_combo.findText(entry["category"])
        if index >= 0:
            self.category_combo.setCurrentIndex(index)
        else:
            self.category_combo.setCurrentText(entry["category"])
        
        self.amount_input.setValue(entry["amount"])
        
        # Change button to Update mode
        self.add_button.setText("💾 Update Entry")
        self.add_button.setStyleSheet("QPushButton { background-color: #2196F3; color: white; font-weight: bold; padding: 5px 15px; }")
        self.add_button.clicked.disconnect()
        self.add_button.clicked.connect(lambda: self.update_entry(entry_id))
    
    def update_entry(self, entry_id: int):
        """Update existing entry"""
        date = self.date_input.text().strip()
        description = self.description_input.text().strip()
        category = self.category_combo.currentText().strip()
        amount = self.amount_input.value()
        
        success, message = self.data_entry.update_entry(
            entry_id=entry_id,
            date=date,
            description=description,
            category=category,
            amount=amount
        )
        
        if success:
            QMessageBox.information(self, "✓ Entry Updated", "Your changes have been saved successfully!")
            self.clear_form()
            self.refresh_table()
            
            # Reset button to Add mode
            self.add_button.setText("✓ Save Entry")
            self.add_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 5px 15px; }")
            self.add_button.clicked.disconnect()
            self.add_button.clicked.connect(self.add_entry)
        else:
            QMessageBox.warning(self, "Cannot Update Entry", message)
    
    def delete_entry(self):
        """Delete selected entry"""
        selected_row = self.table.currentRow()
        if selected_row < 0:
            return
        
        entry_id = int(self.table.item(selected_row, 0).text())
        description = self.table.item(selected_row, 2).text()
        
        reply = QMessageBox.question(
            self, "Delete Entry?",
            f"Are you sure you want to delete this entry?\n\n\"{description}\"\n\nThis action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success, message = self.data_entry.delete_entry(entry_id)
            
            if success:
                self.refresh_table()
                self.update_status()
                QMessageBox.information(self, "✓ Entry Deleted", "The entry has been removed from your data.")
            else:
                QMessageBox.warning(self, "Cannot Delete Entry", message)
    
    def export_data(self, format_type: str):
        """Export data to file"""
        if format_type == "csv":
            filepath, _ = QFileDialog.getSaveFileName(
                self, "Export to CSV", "data_export.csv", "CSV Files (*.csv)"
            )
            if filepath:
                success, message = self.data_sync.export_to_csv(filepath)
        else:  # json
            filepath, _ = QFileDialog.getSaveFileName(
                self, "Export to JSON", "data_export.json", "JSON Files (*.json)"
            )
            if filepath:
                success, message = self.data_sync.export_to_json(filepath)
        
        if filepath:
            if success:
                QMessageBox.information(self, "✓ Export Complete", message)
            else:
                QMessageBox.warning(self, "Export Failed", message)
    
    def import_data(self):
        """Import data from file"""
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Import Data", "", "Data Files (*.csv *.json);;CSV Files (*.csv);;JSON Files (*.json)"
        )
        
        if not filepath:
            return
        
        # Validate file first
        is_valid, message, count = self.data_sync.validate_import_file(filepath)
        
        if not is_valid:
            QMessageBox.warning(self, "Invalid File", f"Cannot import this file:\n\n{message}\n\nPlease select a valid CSV or JSON file.")
            return
        
        # Confirm import
        reply = QMessageBox.question(
            self, "Import Data?",
            f"{message}\n\nDuplicates will be skipped automatically.\n\nProceed with import?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Detect format and import
            if filepath.lower().endswith('.csv'):
                success, message, imported = self.data_sync.import_from_csv(filepath)
            else:
                success, message, imported = self.data_sync.import_from_json(filepath)
            
            if success:
                self.refresh_table()
                self.update_status()
                QMessageBox.information(self, "✓ Import Complete", f"Import successful!\n\n{message}")
            else:
                QMessageBox.warning(self, "Import Failed", f"Could not import data:\n\n{message}")
    
    def update_status(self):
        """Update status label with license info"""
        info = self.data_entry.get_license_info()
        
        license_type = info["license_type"]
        current = info["current_count"]
        limit = info["limit"]
        
        if info["is_pro"]:
            status_text = f"📊 Total Entries: {current} | 🌟 PRO License (Unlimited)"
            color = "green"
        else:
            remaining = info["remaining"]
            percentage = info["percentage"]
            
            if percentage >= 90:
                status_text = f"⚠️ Entries: {current}/{limit} (Only {remaining} left!) | FREE License - Upgrade to PRO for unlimited"
                color = "red"
            elif percentage >= 70:
                status_text = f"📊 Entries: {current}/{limit} ({remaining} remaining) | FREE License - Consider upgrading to PRO"
                color = "orange"
            else:
                status_text = f"📊 Entries: {current}/{limit} ({remaining} remaining) | FREE License"
                color = "blue"
        
        self.status_label.setText(status_text)
        self.status_label.setStyleSheet(f"color: {color}; font-weight: bold; padding: 5px;")
