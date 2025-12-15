"""
LocalFlow - GUI Application
PySide6 desktop application with tabs for rename and CSV conversion
"""
import sys
from pathlib import Path
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QPushButton, QLabel, QLineEdit, QFileDialog,
    QTableView, QMessageBox, QStatusBar, QGroupBox, QComboBox,
    QTextEdit, QDialog, QDialogButtonBox
)
from PySide6.QtGui import QClipboard
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

# Import core modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.renamer import FileRenamer
from core.converter import CSVConverter
from core.license import LicenseManager
from core.history import HistoryManager
from gui.table_model import PreviewTableModel
from gui.data_tab import DataTab
from gui.libreoffice_tab import LibreOfficeTab


class LocalFlowGUI(QMainWindow):
    """Main GUI application for LocalFlow"""
    
    def __init__(self):
        super().__init__()
        
        # Initialize core modules
        self.license_manager = LicenseManager()
        self.history_manager = HistoryManager()
        self.renamer = FileRenamer(self.license_manager, self.history_manager)
        self.converter = CSVConverter(self.license_manager)
        
        # Setup UI
        self.init_ui()
    
    def init_ui(self):
        """Initialize user interface"""
        self.setWindowTitle("LocalFlow - Desktop Automation Tool")
        self.setGeometry(100, 100, 900, 600)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # License status label
        license_type = self.license_manager.get_license_type()
        self.license_label = QLabel(f"License: {license_type}")
        font = QFont()
        font.setBold(True)
        self.license_label.setFont(font)
        
        if license_type == "PRO":
            self.license_label.setStyleSheet("color: green;")
        else:
            self.license_label.setStyleSheet("color: orange;")
        
        main_layout.addWidget(self.license_label)
        
        # Tab widget
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # Create tabs
        self.create_rename_tab()
        self.create_converter_tab()
        self.create_data_tab()
        self.create_libreoffice_tab()
        self.create_license_tab()
        
        # Status bar
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Ready")
    
    def create_rename_tab(self):
        """Create batch rename tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        # Folder selection
        folder_group = QGroupBox("Folder Selection")
        folder_layout = QHBoxLayout()
        folder_group.setLayout(folder_layout)
        
        self.folder_input = QLineEdit()
        self.folder_input.setPlaceholderText("Select folder containing files to rename...")
        folder_layout.addWidget(self.folder_input)
        
        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse_folder)
        folder_layout.addWidget(browse_btn)
        
        layout.addWidget(folder_group)
        
        # Pattern input
        pattern_group = QGroupBox("Rename Pattern")
        pattern_layout = QVBoxLayout()
        pattern_group.setLayout(pattern_layout)
        
        self.pattern_input = QLineEdit()
        self.pattern_input.setPlaceholderText("e.g., {name}_{counter} or Document_{date}_{counter}")
        pattern_layout.addWidget(self.pattern_input)
        
        help_label = QLabel(
            "Variables: {name} = filename, {counter} = number, {date} = date, {time} = time, {ext} = extension"
        )
        help_label.setStyleSheet("color: gray; font-size: 10px;")
        pattern_layout.addWidget(help_label)
        
        layout.addWidget(pattern_group)
        
        # Preview table
        preview_group = QGroupBox("Preview")
        preview_layout = QVBoxLayout()
        preview_group.setLayout(preview_layout)
        
        self.preview_table = QTableView()
        self.preview_model = PreviewTableModel()
        self.preview_table.setModel(self.preview_model)
        self.preview_table.horizontalHeader().setStretchLastSection(True)
        preview_layout.addWidget(self.preview_table)
        
        layout.addWidget(preview_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        preview_btn = QPushButton("Preview")
        preview_btn.clicked.connect(self.preview_rename)
        button_layout.addWidget(preview_btn)
        
        apply_btn = QPushButton("Apply Rename")
        apply_btn.clicked.connect(self.apply_rename)
        button_layout.addWidget(apply_btn)
        
        undo_btn = QPushButton("Undo Last")
        undo_btn.clicked.connect(self.undo_rename)
        button_layout.addWidget(undo_btn)
        
        layout.addLayout(button_layout)
        
        self.tabs.addTab(tab, "Batch Rename")
    
    def create_converter_tab(self):
        """Create CSV converter tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        # File selection
        file_group = QGroupBox("CSV File Selection")
        file_layout = QHBoxLayout()
        file_group.setLayout(file_layout)
        
        self.csv_input = QLineEdit()
        self.csv_input.setPlaceholderText("Select CSV file to convert...")
        file_layout.addWidget(self.csv_input)
        
        browse_csv_btn = QPushButton("Browse")
        browse_csv_btn.clicked.connect(self.browse_csv)
        file_layout.addWidget(browse_csv_btn)
        
        layout.addWidget(file_group)
        
        # Format selection
        format_group = QGroupBox("Output Format")
        format_layout = QHBoxLayout()
        format_group.setLayout(format_layout)
        
        self.format_combo = QComboBox()
        self.format_combo.addItems(["Excel (.xlsx)", "PDF"])
        format_layout.addWidget(self.format_combo)
        
        layout.addWidget(format_group)
        
        # Convert button
        convert_btn = QPushButton("Convert")
        convert_btn.clicked.connect(self.convert_csv)
        layout.addWidget(convert_btn)
        
        # Status text
        self.convert_status = QTextEdit()
        self.convert_status.setReadOnly(True)
        self.convert_status.setMaximumHeight(100)
        layout.addWidget(self.convert_status)
        
        layout.addStretch()
        
        self.tabs.addTab(tab, "CSV Converter")
    
    def create_data_tab(self):
        """Create data entry tab"""
        data_tab = DataTab(self.license_manager)
        self.tabs.addTab(data_tab, "📊 Data")
    
    def create_libreoffice_tab(self):
        """Create LibreOffice conversion tab"""
        libreoffice_tab = LibreOfficeTab()
        self.tabs.addTab(libreoffice_tab, "📄 LibreOffice")
    
    def create_license_tab(self):
        """Create license management tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        # Status display
        status_group = QGroupBox("License Status")
        status_layout = QVBoxLayout()
        status_group.setLayout(status_layout)
        
        status = self.license_manager.get_status()
        
        type_label = QLabel(f"Type: {status['type']}")
        type_label.setFont(QFont("Arial", 12, QFont.Bold))
        status_layout.addWidget(type_label)
        
        machine_label = QLabel(f"Machine ID: {status['machine_id'][:32]}...")
        status_layout.addWidget(machine_label)
        
        limits = status['limits']
        limits_text = f"""
        Limits:
        - Rename: {limits['rename_limit'] or 'Unlimited'}
        - CSV Rows: {limits['csv_row_limit'] or 'Unlimited'}
        - PDF Watermark: {'Yes' if limits['pdf_watermark'] else 'No'}
        """
        limits_label = QLabel(limits_text)
        status_layout.addWidget(limits_label)
        
        layout.addWidget(status_group)
        
        # Get PRO License
        purchase_group = QGroupBox("Get PRO License")
        purchase_layout = QVBoxLayout()
        purchase_group.setLayout(purchase_layout)
        
        info_label = QLabel(
            "Upgrade to PRO for unlimited features!\n"
            "Price: $10 (one-time payment)"
        )
        info_label.setStyleSheet("color: #666; margin: 10px 0;")
        purchase_layout.addWidget(info_label)
        
        purchase_btn = QPushButton("🚀 Get PRO License")
        purchase_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        purchase_btn.clicked.connect(self.show_purchase_dialog)
        purchase_layout.addWidget(purchase_btn)
        
        layout.addWidget(purchase_group)
        
        # Activate PRO
        activate_group = QGroupBox("Activate PRO License")
        activate_layout = QVBoxLayout()
        activate_group.setLayout(activate_layout)
        
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("Enter license key...")
        activate_layout.addWidget(self.key_input)
        
        activate_btn = QPushButton("Activate")
        activate_btn.clicked.connect(self.activate_license)
        activate_layout.addWidget(activate_btn)
        
        layout.addWidget(activate_group)
        
        layout.addStretch()
        
        self.tabs.addTab(tab, "License")
    
    # Event handlers
    def browse_folder(self):
        """Browse for folder"""
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder:
            self.folder_input.setText(folder)
    
    def browse_csv(self):
        """Browse for CSV file"""
        file, _ = QFileDialog.getOpenFileName(
            self, "Select CSV File", "", "CSV Files (*.csv)"
        )
        if file:
            self.csv_input.setText(file)
    
    def preview_rename(self):
        """Preview rename operation"""
        folder = self.folder_input.text()
        pattern = self.pattern_input.text()
        
        if not folder or not pattern:
            QMessageBox.warning(self, "Warning", "Please enter folder and pattern")
            return
        
        try:
            results = self.renamer.preview_rename(folder, pattern)
            self.preview_model.update_data(results)
            
            errors = [r for r in results if r["status"] != "ok"]
            if errors:
                self.statusBar.showMessage(f"Preview: {len(errors)} conflicts found")
            else:
                self.statusBar.showMessage(f"Preview: {len(results)} files ready")
        
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def apply_rename(self):
        """Apply rename operation"""
        folder = self.folder_input.text()
        pattern = self.pattern_input.text()
        
        if not folder or not pattern:
            QMessageBox.warning(self, "Warning", "Please enter folder and pattern")
            return
        
        # Confirm
        reply = QMessageBox.question(
            self, "Confirm", "Apply rename operation?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.No:
            return
        
        try:
            success, message, mappings = self.renamer.apply_rename(folder, pattern)
            
            if success:
                QMessageBox.information(self, "Success", message)
                self.preview_model.clear()
                self.statusBar.showMessage(message)
            else:
                QMessageBox.warning(self, "Failed", message)
        
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def undo_rename(self):
        """Undo last rename"""
        reply = QMessageBox.question(
            self, "Confirm", "Undo last rename operation?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.No:
            return
        
        try:
            success, message = self.renamer.undo_last_rename()
            
            if success:
                QMessageBox.information(self, "Success", message)
                self.statusBar.showMessage(message)
            else:
                QMessageBox.warning(self, "Failed", message)
        
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def convert_csv(self):
        """Convert CSV file"""
        csv_file = self.csv_input.text()
        format_choice = self.format_combo.currentText()
        
        if not csv_file:
            QMessageBox.warning(self, "Warning", "Please select a CSV file")
            return
        
        try:
            if "Excel" in format_choice:
                success, message = self.converter.to_excel(csv_file)
            else:
                success, message = self.converter.to_pdf(csv_file)
            
            self.convert_status.append(message)
            
            if success:
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.warning(self, "Failed", message)
        
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
    
    def show_purchase_dialog(self):
        """Show PRO license purchase dialog"""
        dialog = PurchaseDialog(self.license_manager, self)
        dialog.exec()
    
    def activate_license(self):
        """Activate PRO license"""
        key = self.key_input.text()
        
        if not key:
            QMessageBox.warning(self, "Warning", "Please enter license key")
            return
        
        success = self.license_manager.activate_pro(key)
        
        if success:
            QMessageBox.information(self, "Success", "PRO license activated!")
            self.license_label.setText("License: PRO")
            self.license_label.setStyleSheet("color: green;")
        else:
            QMessageBox.warning(self, "Failed", "Invalid license key")


class PurchaseDialog(QDialog):
    """Dialog for purchasing PRO license"""
    
    def __init__(self, license_manager: LicenseManager, parent=None):
        super().__init__(parent)
        self.license_manager = license_manager
        self.init_ui()
    
    def init_ui(self):
        """Initialize dialog UI"""
        self.setWindowTitle("Get LocalFlow PRO License")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Title
        title = QLabel("🚀 Upgrade to LocalFlow PRO")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Features
        features_group = QGroupBox("PRO Features")
        features_layout = QVBoxLayout()
        features_group.setLayout(features_layout)
        
        features = [
            "✓ Unlimited batch renaming",
            "✓ Unlimited CSV conversions",
            "✓ No PDF watermarks",
            "✓ Unlimited data entries",
            "✓ Priority support",
            "✓ Lifetime license (one-time payment)"
        ]
        
        for feature in features:
            label = QLabel(feature)
            label.setStyleSheet("padding: 5px; font-size: 12px;")
            features_layout.addWidget(label)
        
        layout.addWidget(features_group)
        
        # Price
        price_label = QLabel("Price: $10 USD (one-time)")
        price_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #28a745; margin: 10px 0;")
        layout.addWidget(price_label)
        
        # Machine ID
        machine_group = QGroupBox("Your Machine ID")
        machine_layout = QVBoxLayout()
        machine_group.setLayout(machine_layout)
        
        machine_id = self.license_manager.get_machine_id()
        
        machine_label = QLabel(
            "Copy this Machine ID and include it in your Ko-fi donation message:"
        )
        machine_label.setWordWrap(True)
        machine_layout.addWidget(machine_label)
        
        machine_id_display = QLineEdit(machine_id)
        machine_id_display.setReadOnly(True)
        machine_id_display.setStyleSheet("font-family: monospace; padding: 8px;")
        machine_layout.addWidget(machine_id_display)
        
        copy_btn = QPushButton("📋 Copy Machine ID")
        copy_btn.clicked.connect(lambda: self.copy_machine_id(machine_id))
        machine_layout.addWidget(copy_btn)
        
        layout.addWidget(machine_group)
        
        # Instructions
        instructions_group = QGroupBox("How to Purchase")
        instructions_layout = QVBoxLayout()
        instructions_group.setLayout(instructions_layout)
        
        instructions = QLabel(
            "1. Click 'Copy Machine ID' above\n"
            "2. Click 'Open Ko-fi Payment Page' below\n"
            "3. Make a $10 donation on Ko-fi\n"
            "4. IMPORTANT: Paste your Machine ID in the donation message\n"
            "5. You'll receive your license key via email within 24 hours\n"
            "6. Enter the license key in the 'Activate PRO License' section"
        )
        instructions.setWordWrap(True)
        instructions.setStyleSheet("padding: 10px; line-height: 1.5;")
        instructions_layout.addWidget(instructions)
        
        layout.addWidget(instructions_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        kofi_btn = QPushButton("🎁 Open Ko-fi Payment Page")
        kofi_btn.setStyleSheet("""
            QPushButton {
                background-color: #13C3FF;
                color: white;
                font-weight: bold;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0FA8E0;
            }
        """)
        kofi_btn.clicked.connect(self.open_kofi)
        button_layout.addWidget(kofi_btn)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
    
    def copy_machine_id(self, machine_id: str):
        """Copy machine ID to clipboard"""
        clipboard = QApplication.clipboard()
        clipboard.setText(machine_id)
        QMessageBox.information(
            self,
            "Copied",
            "Machine ID copied to clipboard!\n\n"
            "Remember to paste it in your Ko-fi donation message."
        )
    
    def open_kofi(self):
        """Open Ko-fi payment page"""
        import webbrowser
        
        kofi_url = self.license_manager.generate_kofi_url()
        webbrowser.open(kofi_url)
        
        QMessageBox.information(
            self,
            "Payment Page Opened",
            "Ko-fi payment page opened in your browser.\n\n"
            "Don't forget to include your Machine ID in the donation message!\n\n"
            "You'll receive your license key via email within 24 hours."
        )




def main():
    """Main entry point for GUI"""
    app = QApplication(sys.argv)
    window = LocalFlowGUI()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
