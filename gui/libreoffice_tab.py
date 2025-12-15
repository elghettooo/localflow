"""
LocalFlow - LibreOffice Tab
GUI tab for LibreOffice document conversion
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QPushButton,
    QLabel, QListWidget, QComboBox, QFileDialog, QMessageBox,
    QProgressBar, QLineEdit, QListWidgetItem
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QDragEnterEvent, QDropEvent
from pathlib import Path
from typing import List, Optional
from core.libreoffice_integration import LibreOfficeIntegration


class ConversionWorker(QThread):
    """Background worker for file conversion"""
    progress = Signal(int, int, str)  # current, total, message
    finished = Signal(int, int, list)  # success, failed, errors
    
    def __init__(self, libreoffice: LibreOfficeIntegration, files: List[str], 
                 output_dir: str, format_type: str):
        super().__init__()
        self.libreoffice = libreoffice
        self.files = files
        self.output_dir = output_dir
        self.format_type = format_type
    
    def run(self):
        """Run conversion in background"""
        success_count = 0
        fail_count = 0
        errors = []
        
        for i, file in enumerate(self.files):
            self.progress.emit(i + 1, len(self.files), f"Converting {Path(file).name}...")
            
            if self.format_type == "pdf":
                success, message = self.libreoffice.convert_to_pdf(file, self.output_dir)
            else:  # docx
                success, message = self.libreoffice.convert_to_docx(file, self.output_dir)
            
            if success:
                success_count += 1
            else:
                fail_count += 1
                errors.append(f"{Path(file).name}: {message}")
        
        self.finished.emit(success_count, fail_count, errors)


class LibreOfficeTab(QWidget):
    """LibreOffice document conversion tab"""
    
    def __init__(self):
        super().__init__()
        
        self.libreoffice = LibreOfficeIntegration()
        self.files_to_convert = []
        self.conversion_worker = None
        
        self.init_ui()
        self.check_libreoffice()
    
    def init_ui(self):
        """Initialize user interface"""
        layout = QVBoxLayout()
        
        # Status group
        status_group = QGroupBox("📄 LibreOffice Integration")
        status_layout = QVBoxLayout()
        
        self.status_label = QLabel("Checking LibreOffice installation...")
        status_layout.addWidget(self.status_label)
        
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        # File selection group
        file_group = QGroupBox("📁 Select Documents")
        file_layout = QVBoxLayout()
        
        # Drag & drop area
        self.file_list = QListWidget()
        self.file_list.setAcceptDrops(True)
        self.file_list.setDragEnabled(True)
        self.file_list.setSelectionMode(QListWidget.ExtendedSelection)
        self.file_list.dragEnterEvent = self.drag_enter_event
        self.file_list.dropEvent = self.drop_event
        self.file_list.setStyleSheet("""
            QListWidget {
                border: 2px dashed #aaa;
                border-radius: 5px;
                padding: 10px;
                min-height: 150px;
            }
        """)
        
        drop_label = QLabel("📎 Drag & drop files here or use buttons below")
        drop_label.setAlignment(Qt.AlignCenter)
        drop_label.setStyleSheet("color: gray; font-style: italic;")
        file_layout.addWidget(drop_label)
        
        file_layout.addWidget(self.file_list)
        
        # File buttons
        file_button_layout = QHBoxLayout()
        
        add_files_btn = QPushButton("➕ Add Files")
        add_files_btn.setToolTip("Add individual files")
        add_files_btn.clicked.connect(self.add_files)
        file_button_layout.addWidget(add_files_btn)
        
        add_folder_btn = QPushButton("📂 Add Folder")
        add_folder_btn.setToolTip("Add all documents from a folder")
        add_folder_btn.clicked.connect(self.add_folder)
        file_button_layout.addWidget(add_folder_btn)
        
        clear_btn = QPushButton("🗑️ Clear List")
        clear_btn.setToolTip("Remove all files from list")
        clear_btn.clicked.connect(self.clear_files)
        file_button_layout.addWidget(clear_btn)
        
        file_button_layout.addStretch()
        
        file_layout.addLayout(file_button_layout)
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)
        
        # Conversion settings group
        settings_group = QGroupBox("⚙️ Conversion Settings")
        settings_layout = QHBoxLayout()
        
        settings_layout.addWidget(QLabel("Output Format:"))
        
        self.format_combo = QComboBox()
        self.format_combo.addItems(["PDF", "DOCX"])
        self.format_combo.setToolTip("Select output format")
        settings_layout.addWidget(self.format_combo)
        
        settings_layout.addWidget(QLabel("Output Folder:"))
        
        self.output_input = QLineEdit()
        self.output_input.setPlaceholderText("Same as source (default)")
        self.output_input.setToolTip("Leave empty to save in same folder as source")
        settings_layout.addWidget(self.output_input)
        
        browse_output_btn = QPushButton("📂 Browse")
        browse_output_btn.clicked.connect(self.browse_output)
        settings_layout.addWidget(browse_output_btn)
        
        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)
        
        # Progress group
        progress_group = QGroupBox("📊 Conversion Progress")
        progress_layout = QVBoxLayout()
        
        self.progress_label = QLabel("Ready to convert")
        progress_layout.addWidget(self.progress_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        progress_layout.addWidget(self.progress_bar)
        
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
        # Action buttons
        action_layout = QHBoxLayout()
        
        self.convert_btn = QPushButton("🚀 Convert Documents")
        self.convert_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 10px; }")
        self.convert_btn.setToolTip("Start conversion process")
        self.convert_btn.clicked.connect(self.start_conversion)
        self.convert_btn.setEnabled(False)
        action_layout.addWidget(self.convert_btn)
        
        self.cancel_btn = QPushButton("⏹️ Cancel")
        self.cancel_btn.setVisible(False)
        self.cancel_btn.clicked.connect(self.cancel_conversion)
        action_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(action_layout)
        
        layout.addStretch()
        
        self.setLayout(layout)
    
    def check_libreoffice(self):
        """Check LibreOffice installation"""
        if self.libreoffice.is_available():
            version = self.libreoffice.get_version()
            if version:
                self.status_label.setText(f"✅ LibreOffice installed: {version}")
                self.status_label.setStyleSheet("color: green; font-weight: bold;")
            else:
                self.status_label.setText("✅ LibreOffice installed")
                self.status_label.setStyleSheet("color: green; font-weight: bold;")
        else:
            self.status_label.setText("❌ LibreOffice not found - Please install from libreoffice.org")
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
            self.convert_btn.setEnabled(False)
    
    def drag_enter_event(self, event: QDragEnterEvent):
        """Handle drag enter"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def drop_event(self, event: QDropEvent):
        """Handle file drop"""
        files = []
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if Path(file_path).is_file():
                files.append(file_path)
        
        self.add_files_to_list(files)
        event.acceptProposedAction()
    
    def add_files(self):
        """Add files via dialog"""
        formats = self.libreoffice.get_supported_formats()
        extensions = " ".join([f"*{ext}" for ext in formats["to_pdf"]])
        
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Documents",
            "",
            f"Documents ({extensions});;All Files (*.*)"
        )
        
        if files:
            self.add_files_to_list(files)
    
    def add_folder(self):
        """Add all documents from folder"""
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        
        if folder:
            formats = self.libreoffice.get_supported_formats()
            extensions = formats["to_pdf"]
            
            files = []
            for ext in extensions:
                files.extend(Path(folder).glob(f"*{ext}"))
            
            if files:
                self.add_files_to_list([str(f) for f in files])
            else:
                QMessageBox.information(
                    self,
                    "No Documents Found",
                    f"No supported documents found in folder.\n\nSupported: {', '.join(extensions)}"
                )
    
    def add_files_to_list(self, files: List[str]):
        """Add files to conversion list"""
        added = 0
        for file in files:
            # Check if already in list
            if file not in self.files_to_convert:
                self.files_to_convert.append(file)
                item = QListWidgetItem(f"📄 {Path(file).name}")
                item.setToolTip(file)
                self.file_list.addItem(item)
                added += 1
        
        if added > 0:
            self.update_ui_state()
            self.progress_label.setText(f"Ready to convert {len(self.files_to_convert)} file(s)")
    
    def clear_files(self):
        """Clear file list"""
        self.files_to_convert.clear()
        self.file_list.clear()
        self.update_ui_state()
        self.progress_label.setText("Ready to convert")
    
    def browse_output(self):
        """Browse for output folder"""
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if folder:
            self.output_input.setText(folder)
    
    def update_ui_state(self):
        """Update UI based on state"""
        has_files = len(self.files_to_convert) > 0
        has_libreoffice = self.libreoffice.is_available()
        
        self.convert_btn.setEnabled(has_files and has_libreoffice)
    
    def start_conversion(self):
        """Start conversion process"""
        if not self.files_to_convert:
            return
        
        output_dir = self.output_input.text().strip() or None
        format_type = self.format_combo.currentText().lower()
        
        # Disable UI during conversion
        self.convert_btn.setEnabled(False)
        self.file_list.setEnabled(False)
        self.format_combo.setEnabled(False)
        self.output_input.setEnabled(False)
        
        # Show progress
        self.progress_bar.setVisible(True)
        self.progress_bar.setMaximum(len(self.files_to_convert))
        self.progress_bar.setValue(0)
        self.cancel_btn.setVisible(True)
        
        # Start worker thread
        self.conversion_worker = ConversionWorker(
            self.libreoffice,
            self.files_to_convert.copy(),
            output_dir,
            format_type
        )
        self.conversion_worker.progress.connect(self.on_progress)
        self.conversion_worker.finished.connect(self.on_finished)
        self.conversion_worker.start()
    
    def on_progress(self, current: int, total: int, message: str):
        """Update progress"""
        self.progress_bar.setValue(current)
        self.progress_label.setText(f"{message} ({current}/{total})")
    
    def on_finished(self, success: int, failed: int, errors: List[str]):
        """Handle conversion completion"""
        # Re-enable UI
        self.convert_btn.setEnabled(True)
        self.file_list.setEnabled(True)
        self.format_combo.setEnabled(True)
        self.output_input.setEnabled(True)
        self.cancel_btn.setVisible(False)
        self.progress_bar.setVisible(False)
        
        # Show results
        if failed == 0:
            QMessageBox.information(
                self,
                "✅ Conversion Complete",
                f"Successfully converted {success} file(s)!"
            )
            self.progress_label.setText(f"✅ Converted {success} file(s) successfully")
            self.clear_files()
        else:
            error_msg = f"Converted: {success}\nFailed: {failed}\n\nErrors:\n" + "\n".join(errors[:5])
            if len(errors) > 5:
                error_msg += f"\n... and {len(errors) - 5} more"
            
            QMessageBox.warning(
                self,
                "⚠️ Conversion Completed with Errors",
                error_msg
            )
            self.progress_label.setText(f"⚠️ Converted {success}, failed {failed}")
    
    def cancel_conversion(self):
        """Cancel ongoing conversion"""
        if self.conversion_worker and self.conversion_worker.isRunning():
            reply = QMessageBox.question(
                self,
                "Cancel Conversion?",
                "Are you sure you want to cancel the conversion?",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.conversion_worker.terminate()
                self.conversion_worker.wait()
                
                # Reset UI
                self.convert_btn.setEnabled(True)
                self.file_list.setEnabled(True)
                self.format_combo.setEnabled(True)
                self.output_input.setEnabled(True)
                self.cancel_btn.setVisible(False)
                self.progress_bar.setVisible(False)
                self.progress_label.setText("Conversion cancelled")
