"""
LocalFlow - Application Launcher
Entry point for both CLI and GUI modes
"""
import sys
from pathlib import Path


def main():
    """Main application launcher"""
    # Check if running with command-line arguments
    if len(sys.argv) > 1:
        # CLI mode
        from cli.main import main as cli_main
        cli_main()
    else:
        # GUI mode
        from gui.app import main as gui_main
        gui_main()


if __name__ == "__main__":
    main()
