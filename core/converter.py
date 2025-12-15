"""
LocalFlow - CSV Converter
Convert CSV files to Excel and PDF formats
"""
import pandas as pd
from pathlib import Path
from typing import Tuple, Optional
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from .license import LicenseManager


class CSVConverter:
    """Convert CSV files to Excel and PDF"""
    
    def __init__(self, license_manager: Optional[LicenseManager] = None):
        self.license_manager = license_manager or LicenseManager()
    
    def to_excel(self, csv_file: str, output_file: Optional[str] = None) -> Tuple[bool, str]:
        """
        Convert CSV to Excel (.xlsx)
        
        Args:
            csv_file: Path to CSV file
            output_file: Output path (optional, defaults to same name with .xlsx)
        
        Returns:
            Tuple of (success, message)
        """
        try:
            csv_path = Path(csv_file)
            if not csv_path.exists():
                return False, f"File not found: {csv_file}"
            
            # Read CSV
            df = pd.read_csv(csv_path)
            
            # Apply license limits
            limits = self.license_manager.get_limits()
            row_limit = limits["csv_row_limit"]
            
            if row_limit and len(df) > row_limit:
                return False, f"FREE tier limited to {row_limit} rows. Upgrade to PRO for unlimited."
            
            # Determine output file
            if output_file is None:
                output_file = csv_path.with_suffix('.xlsx')
            else:
                output_file = Path(output_file)
            
            # Convert to Excel
            df.to_excel(output_file, index=False, engine='openpyxl')
            
            return True, f"Successfully converted to {output_file}"
        
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def to_pdf(self, csv_file: str, output_file: Optional[str] = None) -> Tuple[bool, str]:
        """
        Convert CSV to PDF with table formatting
        
        Args:
            csv_file: Path to CSV file
            output_file: Output path (optional, defaults to same name with .pdf)
        
        Returns:
            Tuple of (success, message)
        """
        try:
            csv_path = Path(csv_file)
            if not csv_path.exists():
                return False, f"File not found: {csv_file}"
            
            # Read CSV
            df = pd.read_csv(csv_path)
            
            # Apply license limits
            limits = self.license_manager.get_limits()
            row_limit = limits["csv_row_limit"]
            add_watermark = limits["pdf_watermark"]
            
            if row_limit and len(df) > row_limit:
                return False, f"FREE tier limited to {row_limit} rows. Upgrade to PRO for unlimited."
            
            # Determine output file
            if output_file is None:
                output_file = csv_path.with_suffix('.pdf')
            else:
                output_file = Path(output_file)
            
            # Create PDF
            doc = SimpleDocTemplate(
                str(output_file),
                pagesize=landscape(A4),
                rightMargin=30,
                leftMargin=30,
                topMargin=30,
                bottomMargin=30
            )
            
            elements = []
            
            # Add watermark for FREE tier
            if add_watermark:
                styles = getSampleStyleSheet()
                watermark = Paragraph(
                    "<para align=center><b>Generated with LocalFlow FREE - Upgrade to PRO to remove watermark</b></para>",
                    styles['Normal']
                )
                elements.append(watermark)
            
            # Prepare table data
            data = [df.columns.tolist()] + df.values.tolist()
            
            # Create table
            table = Table(data)
            
            # Style the table
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
            ]))
            
            elements.append(table)
            
            # Build PDF
            doc.build(elements)
            
            return True, f"Successfully converted to {output_file}"
        
        except Exception as e:
            return False, f"Error: {str(e)}"
