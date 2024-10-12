"""Terminal utilities for the CLI Environment Decorator."""

from __future__ import annotations

import os
import sys
from typing import Optional


class TerminalManager:
    """Manages terminal interactions and properties."""

    def __init__(self, stream=None):
        """Initialize the terminal manager.
        
        Args:
            stream: The stream to write to (defaults to sys.stderr).
        """
        self.stream = stream or sys.stderr

    def is_terminal(self) -> bool:
        """Check if the output stream is a TTY.
        
        Returns:
            True if the output stream is a terminal, False otherwise.
        """
        return hasattr(self.stream, 'isatty') and self.stream.isatty()

    def get_terminal_width(self) -> int:
        """Get the width of the terminal.
        
        Returns:
            The width of the terminal in columns.
        """
        # Try to get terminal width from os.get_terminal_size
        try:
            size = os.get_terminal_size(self.stream.fileno())
            return size.columns
        except (OSError, AttributeError):
            # Fallback for non-terminal environments or errors
            return 80

    def print_footer(self, footer_text: str) -> None:
        """Print the footer text to the terminal.
        
        Args:
            footer_text: The formatted footer string to print.
        """
        # Only print if we're in a terminal and not piping
        if self.is_terminal():
            # Print to stderr to avoid interfering with stdout pipelines
            print(footer_text, file=self.stream, end="")
