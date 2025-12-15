"""
LocalFlow - Command Line Interface
Typer-based CLI for all LocalFlow operations
"""
import typer
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich import print as rprint

# Import core modules
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.renamer import FileRenamer
from core.converter import CSVConverter
from core.watcher import FolderWatcher
from core.license import LicenseManager
from core.history import HistoryManager
from core.data_entry import DataEntry
from core.sync import DataSync
from core.libreoffice_integration import LibreOfficeIntegration

app = typer.Typer(
    name="localflow",
    help="LocalFlow - Desktop Automation Tool for Windows",
    add_completion=False
)

console = Console()

# Initialize managers
license_manager = LicenseManager()
history_manager = HistoryManager()
renamer = FileRenamer(license_manager, history_manager)
converter = CSVConverter(license_manager)
watcher = FolderWatcher(license_manager, history_manager)
data_entry = DataEntry(license_manager=license_manager)
data_sync = DataSync(data_entry=data_entry, license_manager=license_manager)
libreoffice = LibreOfficeIntegration()


@app.command()
def preview(
    folder: str = typer.Argument(..., help="Folder containing files to rename"),
    pattern: str = typer.Argument(..., help="Rename pattern (e.g., '{name}_{counter}')")
):
    """Preview batch rename without applying changes"""
    try:
        results = renamer.preview_rename(folder, pattern)
        
        # Create table
        table = Table(title=f"Rename Preview: {len(results)} files")
        table.add_column("Original Name", style="cyan")
        table.add_column("New Name", style="green")
        table.add_column("Status", style="yellow")
        
        for item in results:
            status_color = "green" if item["status"] == "ok" else "red"
            table.add_row(
                item["old_name"],
                item["new_name"],
                f"[{status_color}]{item['status']}[/{status_color}]"
            )
        
        console.print(table)
        
        # Show warnings
        errors = [r for r in results if r["status"] != "ok"]
        if errors:
            rprint(f"\n[red]⚠ Warning: {len(errors)} conflicts found. Fix before applying.[/red]")
        else:
            rprint(f"\n[green]✓ All files ready to rename. Use 'localflow run' to apply.[/green]")
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def run(
    folder: str = typer.Argument(..., help="Folder containing files to rename"),
    pattern: str = typer.Argument(..., help="Rename pattern (e.g., '{name}_{counter}')")
):
    """Execute batch rename operation"""
    try:
        success, message, mappings = renamer.apply_rename(folder, pattern)
        
        if success:
            rprint(f"[green]✓ {message}[/green]")
        else:
            rprint(f"[red]✗ {message}[/red]")
            raise typer.Exit(1)
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def undo():
    """Undo last rename operation"""
    try:
        success, message = renamer.undo_last_rename()
        
        if success:
            rprint(f"[green]✓ {message}[/green]")
        else:
            rprint(f"[yellow]⚠ {message}[/yellow]")
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def watch(
    folder: str = typer.Argument(..., help="Folder to watch"),
    pattern: str = typer.Argument(..., help="Rename pattern for new files")
):
    """Watch folder and auto-rename new files (Press Ctrl+C to stop)"""
    try:
        def log_callback(msg: str):
            console.print(f"[dim]{msg}[/dim]")
        
        success = watcher.start_watching(folder, pattern, log_callback)
        
        if not success:
            rprint("[red]Failed to start watcher[/red]")
            raise typer.Exit(1)
        
        rprint("[green]Watcher started. Press Ctrl+C to stop...[/green]")
        
        # Keep running until interrupted
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            watcher.stop_watching(log_callback)
            rprint("\n[yellow]Watcher stopped[/yellow]")
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def convert(
    file: str = typer.Argument(..., help="CSV file to convert"),
    format: str = typer.Argument(..., help="Output format: 'excel' or 'pdf'"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Output file path")
):
    """Convert CSV to Excel or PDF"""
    try:
        if format.lower() == "excel":
            success, message = converter.to_excel(file, output)
        elif format.lower() == "pdf":
            success, message = converter.to_pdf(file, output)
        else:
            rprint(f"[red]Invalid format: {format}. Use 'excel' or 'pdf'[/red]")
            raise typer.Exit(1)
        
        if success:
            rprint(f"[green]✓ {message}[/green]")
        else:
            rprint(f"[red]✗ {message}[/red]")
            raise typer.Exit(1)
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def license(
    activate: Optional[str] = typer.Option(None, "--activate", "-a", help="Activate PRO license with key"),
    generate: bool = typer.Option(False, "--generate", "-g", help="Generate license key for this machine")
):
    """Show license status or activate PRO license"""
    try:
        if generate:
            key = license_manager.generate_license_key()
            rprint(f"\n[cyan]License Key for this machine:[/cyan]")
            rprint(f"[yellow]{key}[/yellow]\n")
            rprint("[dim]Save this key to activate PRO features[/dim]")
            return
        
        if activate:
            success = license_manager.activate_pro(activate)
            if success:
                rprint("[green]✓ PRO license activated successfully![/green]")
            else:
                rprint("[red]✗ Invalid license key[/red]")
                raise typer.Exit(1)
            return
        
        # Show status
        status = license_manager.get_status()
        
        rprint("\n[bold]LocalFlow License Status[/bold]")
        rprint(f"Type: [{'green' if status['type'] == 'PRO' else 'yellow'}]{status['type']}[/]")
        rprint(f"Machine ID: [dim]{status['machine_id'][:16]}...[/dim]")
        
        limits = status['limits']
        rprint("\n[bold]Limits:[/bold]")
        rprint(f"  Rename: {limits['rename_limit'] or 'Unlimited'}")
        rprint(f"  CSV Rows: {limits['csv_row_limit'] or 'Unlimited'}")
        rprint(f"  PDF Watermark: {'Yes' if limits['pdf_watermark'] else 'No'}")
        
        if status['type'] == 'FREE':
            rprint("\n[yellow]Upgrade to PRO for unlimited features![/yellow]")
            rprint("[dim]Use 'localflow license --generate' to get your license key[/dim]")
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


# Data Entry Commands
@app.command(name="data-add")
def data_add(
    date: str = typer.Option(..., "--date", "-d", help="Entry date (YYYY-MM-DD)"),
    description: str = typer.Option(..., "--desc", help="Entry description"),
    category: str = typer.Option(..., "--category", "-c", help="Entry category"),
    amount: float = typer.Option(..., "--amount", "-a", help="Amount (positive or negative)")
):
    """Add a new data entry"""
    try:
        success, message, entry_id = data_entry.add_entry(
            date=date,
            description=description,
            category=category,
            amount=amount
        )
        
        if success:
            rprint(f"[green]✓ {message}[/green]")
            rprint(f"[dim]Entry ID: {entry_id}[/dim]")
        else:
            rprint(f"[red]✗ {message}[/red]")
            raise typer.Exit(1)
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command(name="data-list")
def data_list(
    limit: int = typer.Option(10, "--limit", "-n", help="Number of entries to show"),
    category: Optional[str] = typer.Option(None, "--category", "-c", help="Filter by category")
):
    """List data entries"""
    try:
        entries = data_entry.get_entries(
            limit=limit,
            filter_category=category,
            order_by="date",
            order_desc=True
        )
        
        if not entries:
            rprint("[yellow]No entries found[/yellow]")
            return
        
        # Create table
        table = Table(title=f"Data Entries ({len(entries)} shown)")
        table.add_column("ID", style="dim")
        table.add_column("Date", style="cyan")
        table.add_column("Description", style="white")
        table.add_column("Category", style="yellow")
        table.add_column("Amount", style="green", justify="right")
        
        for entry in entries:
            amount_str = f"{entry['amount']:.2f}"
            amount_color = "green" if entry['amount'] > 0 else "red" if entry['amount'] < 0 else "white"
            
            table.add_row(
                str(entry['id']),
                entry['date'],
                entry['description'][:40] + "..." if len(entry['description']) > 40 else entry['description'],
                entry['category'],
                f"[{amount_color}]{amount_str}[/{amount_color}]"
            )
        
        console.print(table)
        
        # Show license info
        info = data_entry.get_license_info()
        if not info['is_pro']:
            rprint(f"\n[dim]Entries: {info['current_count']}/{info['limit']} (FREE) | {info['remaining']} remaining[/dim]")
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command(name="data-export")
def data_export(
    filepath: str = typer.Argument(..., help="Output file path (.csv or .json)"),
    format: Optional[str] = typer.Option(None, "--format", "-f", help="Format: csv or json (auto-detected from extension)")
):
    """Export data entries to file"""
    try:
        # Auto-detect format from extension
        if format is None:
            if filepath.lower().endswith('.csv'):
                format = 'csv'
            elif filepath.lower().endswith('.json'):
                format = 'json'
            else:
                rprint("[red]Cannot detect format. Use .csv or .json extension, or specify --format[/red]")
                raise typer.Exit(1)
        
        if format.lower() == 'csv':
            success, message = data_sync.export_to_csv(filepath)
        elif format.lower() == 'json':
            success, message = data_sync.export_to_json(filepath)
        else:
            rprint(f"[red]Invalid format: {format}. Use 'csv' or 'json'[/red]")
            raise typer.Exit(1)
        
        if success:
            rprint(f"[green]✓ {message}[/green]")
        else:
            rprint(f"[red]✗ {message}[/red]")
            raise typer.Exit(1)
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command(name="data-import")
def data_import(
    filepath: str = typer.Argument(..., help="Input file path (.csv or .json)"),
    skip_duplicates: bool = typer.Option(True, "--skip-duplicates/--no-skip-duplicates", help="Skip duplicate entries")
):
    """Import data entries from file"""
    try:
        # Validate file first
        is_valid, message, count = data_sync.validate_import_file(filepath)
        
        if not is_valid:
            rprint(f"[red]✗ {message}[/red]")
            raise typer.Exit(1)
        
        rprint(f"[cyan]{message}[/cyan]")
        
        # Detect format and import
        if filepath.lower().endswith('.csv'):
            success, message, imported = data_sync.import_from_csv(filepath, skip_duplicates)
        elif filepath.lower().endswith('.json'):
            success, message, imported = data_sync.import_from_json(filepath, skip_duplicates)
        else:
            rprint("[red]Unsupported file format. Use .csv or .json[/red]")
            raise typer.Exit(1)
        
        if success:
            rprint(f"[green]✓ {message}[/green]")
        else:
            rprint(f"[red]✗ {message}[/red]")
            raise typer.Exit(1)
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command(name="data-stats")
def data_stats(
    date_from: Optional[str] = typer.Option(None, "--from", help="Start date (YYYY-MM-DD)"),
    date_to: Optional[str] = typer.Option(None, "--to", help="End date (YYYY-MM-DD)")
):
    """Show data entry statistics"""
    try:
        stats = data_entry.get_statistics(date_from, date_to)
        
        if stats['total_entries'] == 0:
            rprint("[yellow]No entries found[/yellow]")
            return
        
        rprint("\n[bold]Data Entry Statistics[/bold]")
        rprint(f"Total Entries: [cyan]{stats['total_entries']}[/cyan]")
        rprint(f"Total Amount: [{'green' if stats['total_amount'] > 0 else 'red'}]{stats['total_amount']:.2f}[/]")
        
        if stats['date_range']:
            rprint(f"Date Range: [dim]{stats['date_range']['from']} to {stats['date_range']['to']}[/dim]")
        
        rprint("\n[bold]By Category:[/bold]")
        for category, data in stats['by_category'].items():
            color = "green" if data['total'] > 0 else "red" if data['total'] < 0 else "white"
            rprint(f"  {category}: [cyan]{data['count']}[/cyan] entries, [{color}]{data['total']:.2f}[/{color}]")
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command(name="data-delete")
def data_delete(
    entry_id: int = typer.Argument(..., help="Entry ID to delete"),
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation")
):
    """Delete a data entry by ID"""
    try:
        # Get entry details first
        entry = data_entry.get_entry_by_id(entry_id)
        
        if not entry:
            rprint(f"[red]Entry ID {entry_id} not found[/red]")
            raise typer.Exit(1)
        
        # Show entry details
        rprint(f"\n[yellow]Entry to delete:[/yellow]")
        rprint(f"  ID: {entry['id']}")
        rprint(f"  Date: {entry['date']}")
        rprint(f"  Description: {entry['description']}")
        rprint(f"  Category: {entry['category']}")
        rprint(f"  Amount: {entry['amount']:.2f}")
        
        # Confirm unless --force
        if not force:
            confirm = typer.confirm("\nAre you sure you want to delete this entry?")
            if not confirm:
                rprint("[yellow]Cancelled[/yellow]")
                return
        
        success, message = data_entry.delete_entry(entry_id)
        
        if success:
            rprint(f"[green]✓ {message}[/green]")
        else:
            rprint(f"[red]✗ {message}[/red]")
            raise typer.Exit(1)
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


# LibreOffice Integration Commands
@app.command(name="office-pdf")
def office_to_pdf(
    input_file: str = typer.Argument(..., help="Input document file"),
    output_dir: Optional[str] = typer.Option(None, "--output", "-o", help="Output directory")
):
    """Convert document to PDF using LibreOffice"""
    try:
        if not libreoffice.is_available():
            rprint("[red]✗ LibreOffice not found. Please install LibreOffice first.[/red]")
            rprint("[dim]Download from: https://www.libreoffice.org/download/[/dim]")
            raise typer.Exit(1)
        
        success, message = libreoffice.convert_to_pdf(input_file, output_dir)
        
        if success:
            rprint(f"[green]✓ {message}[/green]")
        else:
            rprint(f"[red]✗ {message}[/red]")
            raise typer.Exit(1)
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command(name="office-docx")
def office_to_docx(
    input_file: str = typer.Argument(..., help="Input document file"),
    output_dir: Optional[str] = typer.Option(None, "--output", "-o", help="Output directory")
):
    """Convert document to DOCX using LibreOffice"""
    try:
        if not libreoffice.is_available():
            rprint("[red]✗ LibreOffice not found. Please install LibreOffice first.[/red]")
            rprint("[dim]Download from: https://www.libreoffice.org/download/[/dim]")
            raise typer.Exit(1)
        
        success, message = libreoffice.convert_to_docx(input_file, output_dir)
        
        if success:
            rprint(f"[green]✓ {message}[/green]")
        else:
            rprint(f"[red]✗ {message}[/red]")
            raise typer.Exit(1)
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command(name="office-batch-pdf")
def office_batch_pdf(
    folder: str = typer.Argument(..., help="Folder containing documents"),
    output_dir: Optional[str] = typer.Option(None, "--output", "-o", help="Output directory"),
    extensions: str = typer.Option(".doc,.docx,.odt", "--ext", help="File extensions to convert (comma-separated)")
):
    """Batch convert documents to PDF"""
    try:
        if not libreoffice.is_available():
            rprint("[red]✗ LibreOffice not found. Please install LibreOffice first.[/red]")
            raise typer.Exit(1)
        
        from pathlib import Path
        folder_path = Path(folder)
        
        if not folder_path.exists():
            rprint(f"[red]Folder not found: {folder}[/red]")
            raise typer.Exit(1)
        
        # Get all files with specified extensions
        ext_list = [e.strip() for e in extensions.split(',')]
        files = []
        for ext in ext_list:
            files.extend(folder_path.glob(f"*{ext}"))
        
        if not files:
            rprint(f"[yellow]No files found with extensions: {extensions}[/yellow]")
            return
        
        rprint(f"[cyan]Found {len(files)} files to convert...[/cyan]")
        
        success_count, fail_count, failed = libreoffice.batch_convert_to_pdf(
            [str(f) for f in files],
            output_dir
        )
        
        rprint(f"\n[green]✓ Converted: {success_count}[/green]")
        if fail_count > 0:
            rprint(f"[red]✗ Failed: {fail_count}[/red]")
            for error in failed:
                rprint(f"  [dim]{error}[/dim]")
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command(name="office-info")
def office_info():
    """Show LibreOffice installation info"""
    try:
        if not libreoffice.is_available():
            rprint("[red]✗ LibreOffice not found[/red]")
            rprint("\n[yellow]Please install LibreOffice:[/yellow]")
            rprint("  Download: https://www.libreoffice.org/download/")
            rprint("  Install to default location (C:\\Program Files\\LibreOffice)")
            raise typer.Exit(1)
        
        version = libreoffice.get_version()
        formats = libreoffice.get_supported_formats()
        
        rprint("\n[bold]LibreOffice Integration[/bold]")
        rprint(f"Status: [green]✓ Installed[/green]")
        rprint(f"Path: [dim]{libreoffice.libreoffice_path}[/dim]")
        
        if version:
            rprint(f"Version: [cyan]{version}[/cyan]")
        
        rprint("\n[bold]Supported Conversions:[/bold]")
        rprint(f"  To PDF: [dim]{', '.join(formats['to_pdf'])}[/dim]")
        rprint(f"  To DOCX: [dim]{', '.join(formats['to_docx'])}[/dim]")
    
    except Exception as e:
        rprint(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


def main():
    """Main entry point for CLI"""
    app()


if __name__ == "__main__":
    main()
