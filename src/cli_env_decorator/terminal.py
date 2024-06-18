"""Terminal utilities for CLI environment decorator."""

import os
import sys
from typing import Optional


class TerminalInfo:
    """Provides information about the current terminal."""

    @staticmethod
    def get_width() -> int:
        """Get terminal width in characters.

        Returns:
            Terminal width or default if not determinable
        """
        try:
            # Try to get terminal size from os module
            size = os.get_terminal_size()
            return size.columns
        except OSError:
            # Fallback to environment variable or default
            return int(os.environ.get('COLUMNS', 80))

    @staticmethod
    def get_height() -> int:
        """Get terminal height in lines.

        Returns:
            Terminal height or default if not determinable
        """
        try:
            size = os.get_terminal_size()
            return size.lines
        except OSError:
            return int(os.environ.get('LINES', 24))

    @staticmethod
    def supports_color() -> bool:
        """Check if terminal supports color output.

        Returns:
            True if terminal supports color
        """
        # Check common indicators of color support
        if sys.platform == 'win32':
            # Windows 10+ supports ANSI escape sequences
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                return kernel32.GetConsoleMode(kernel32.GetStdHandle(-11)) & 0x0004
            except:  # noqa: E722
                return False
        
        # Unix-like systems
        return (
            os.environ.get('TERM') != 'dumb' and
            sys.stdout.isatty()
        )

    @staticmethod
    def is_interactive() -> bool:
        """Check if running in interactive terminal.

        Returns:
            True if terminal is interactive
        """
        return sys.stdin.isatty() and sys.stdout.isatty()
