"""Terminal utilities for size and cursor management."""
import os
import shutil
from typing import Tuple


class Terminal:
    """Utility class for terminal operations."""

    def __init__(self):
        """Initialize terminal utilities."""
        self._supports_ansi: Optional[bool] = None

    @staticmethod
    def get_size() -> Tuple[int, int]:
        """Get terminal size (width, height).

        Returns:
            Tuple of (width, height)
        """
        try:
            # Try to get size from shutil
            size = shutil.get_terminal_size()
            return (size.columns, size.lines)
        except (AttributeError, OSError):
            # Fallback to environment variables or defaults
            try:
                width = int(os.environ.get("COLUMNS", "80"))
                height = int(os.environ.get("LINES", "24"))
                return (width, height)
            except (ValueError, TypeError):
                return (80, 24)

    def get_width(self) -> int:
        """Get terminal width in columns.

        Returns:
            Terminal width
        """
        return self.get_size()[0]

    def get_height(self) -> int:
        """Get terminal height in lines.

        Returns:
            Terminal height
        """
        return self.get_size()[1]

    def supports_ansi(self) -> bool:
        """Check if terminal supports ANSI escape codes.

        Returns:
            True if ANSI codes are supported
        """
        if self._supports_ansi is not None:
            return self._supports_ansi

        # Check for common indicators of ANSI support
        if os.environ.get("TERM") == "dumb":
            self._supports_ansi = False
            return False

        if os.environ.get("COLORTERM"):
            self._supports_ansi = True
            return True

        if os.name == "nt":
            # Windows 10+ supports ANSI with some configuration
            try:
                import ctypes
                import sys

                kernel32 = ctypes.windll.kernel32
                # Enable virtual terminal processing
                mode = ctypes.c_ulong()
                handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
                kernel32.GetConsoleMode(handle, ctypes.byref(mode))
                mode.value |= 0x0004
                kernel32.SetConsoleMode(handle, mode)
                self._supports_ansi = True
            except Exception:
                # Fallback check
                self._supports_ansi = sys.stdout.isatty()
        else:
            # Unix-like systems typically support ANSI
            self._supports_ansi = os.isatty(1)  # stdout

        return self._supports_ansi

    @staticmethod
    def hide_cursor() -> None:
        """Hide the terminal cursor using ANSI codes."""
        print("\033[?25l", end="")

    @staticmethod
    def show_cursor() -> None:
        """Show the terminal cursor using ANSI codes."""
        print("\033[?25h", end="")

    @staticmethod
    def clear_screen() -> None:
        """Clear the terminal screen."""
        print("\033[2J", end="")
        print("\033[H", end="")
