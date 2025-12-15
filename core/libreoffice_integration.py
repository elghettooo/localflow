"""
LocalFlow - LibreOffice Integration
Seamless integration with LibreOffice for document automation
"""
import subprocess
from pathlib import Path
from typing import Optional, Tuple, List
import platform


class LibreOfficeIntegration:
    """Handles LibreOffice integration for document operations"""
    
    def __init__(self):
        self.libreoffice_path = self._find_libreoffice()
    
    def _find_libreoffice(self) -> Optional[Path]:
        """Find LibreOffice installation path"""
        # Common LibreOffice paths on Windows
        possible_paths = [
            Path("C:/Program Files/LibreOffice/program/soffice.exe"),
            Path("C:/Program Files (x86)/LibreOffice/program/soffice.exe"),
            Path(r"C:\Program Files\LibreOffice\program\soffice.exe"),
            Path(r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"),
        ]
        
        for path in possible_paths:
            if path.exists():
                return path
        
        return None
    
    def is_available(self) -> bool:
        """Check if LibreOffice is installed"""
        return self.libreoffice_path is not None
    
    def convert_to_pdf(self, input_file: str, output_dir: Optional[str] = None) -> Tuple[bool, str]:
        """
        Convert document to PDF using LibreOffice
        
        Supported formats: .doc, .docx, .odt, .xls, .xlsx, .ods, .ppt, .pptx, .odp
        
        Args:
            input_file: Path to input document
            output_dir: Output directory (default: same as input)
        
        Returns:
            Tuple of (success, message)
        """
        if not self.is_available():
            return False, "LibreOffice not found. Please install LibreOffice first."
        
        input_path = Path(input_file)
        if not input_path.exists():
            return False, f"Input file not found: {input_file}"
        
        # Determine output directory
        if output_dir:
            out_dir = Path(output_dir)
        else:
            out_dir = input_path.parent
        
        out_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # Run LibreOffice headless conversion
            cmd = [
                str(self.libreoffice_path),
                "--headless",
                "--convert-to", "pdf",
                "--outdir", str(out_dir),
                str(input_path)
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                output_file = out_dir / f"{input_path.stem}.pdf"
                return True, f"Converted to PDF: {output_file}"
            else:
                return False, f"Conversion failed: {result.stderr}"
        
        except subprocess.TimeoutExpired:
            return False, "Conversion timeout (60s exceeded)"
        except Exception as e:
            return False, f"Error during conversion: {e}"
    
    def batch_convert_to_pdf(self, input_files: List[str], 
                            output_dir: Optional[str] = None) -> Tuple[int, int, List[str]]:
        """
        Batch convert multiple documents to PDF
        
        Args:
            input_files: List of input file paths
            output_dir: Output directory
        
        Returns:
            Tuple of (success_count, fail_count, failed_files)
        """
        success_count = 0
        fail_count = 0
        failed_files = []
        
        for file in input_files:
            success, message = self.convert_to_pdf(file, output_dir)
            if success:
                success_count += 1
            else:
                fail_count += 1
                failed_files.append(f"{Path(file).name}: {message}")
        
        return success_count, fail_count, failed_files
    
    def convert_to_docx(self, input_file: str, output_dir: Optional[str] = None) -> Tuple[bool, str]:
        """
        Convert document to DOCX using LibreOffice
        
        Supported formats: .doc, .odt, .rtf, .txt
        
        Args:
            input_file: Path to input document
            output_dir: Output directory (default: same as input)
        
        Returns:
            Tuple of (success, message)
        """
        if not self.is_available():
            return False, "LibreOffice not found. Please install LibreOffice first."
        
        input_path = Path(input_file)
        if not input_path.exists():
            return False, f"Input file not found: {input_file}"
        
        # Determine output directory
        if output_dir:
            out_dir = Path(output_dir)
        else:
            out_dir = input_path.parent
        
        out_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # Run LibreOffice headless conversion
            cmd = [
                str(self.libreoffice_path),
                "--headless",
                "--convert-to", "docx",
                "--outdir", str(out_dir),
                str(input_path)
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                output_file = out_dir / f"{input_path.stem}.docx"
                return True, f"Converted to DOCX: {output_file}"
            else:
                return False, f"Conversion failed: {result.stderr}"
        
        except subprocess.TimeoutExpired:
            return False, "Conversion timeout (60s exceeded)"
        except Exception as e:
            return False, f"Error during conversion: {e}"
    
    def open_in_libreoffice(self, file_path: str) -> Tuple[bool, str]:
        """
        Open file in LibreOffice
        
        Args:
            file_path: Path to file to open
        
        Returns:
            Tuple of (success, message)
        """
        if not self.is_available():
            return False, "LibreOffice not found. Please install LibreOffice first."
        
        input_path = Path(file_path)
        if not input_path.exists():
            return False, f"File not found: {file_path}"
        
        try:
            subprocess.Popen([str(self.libreoffice_path), str(input_path)])
            return True, f"Opened in LibreOffice: {input_path.name}"
        except Exception as e:
            return False, f"Error opening file: {e}"
    
    def get_version(self) -> Optional[str]:
        """Get LibreOffice version"""
        if not self.is_available():
            return None
        
        try:
            result = subprocess.run(
                [str(self.libreoffice_path), "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.stdout.strip()
        except:
            return None
    
    def get_supported_formats(self) -> dict:
        """Get list of supported file formats"""
        return {
            "to_pdf": [".doc", ".docx", ".odt", ".xls", ".xlsx", ".ods", ".ppt", ".pptx", ".odp", ".rtf", ".txt"],
            "to_docx": [".doc", ".odt", ".rtf", ".txt"],
            "to_xlsx": [".xls", ".ods", ".csv"],
            "to_pptx": [".ppt", ".odp"]
        }
