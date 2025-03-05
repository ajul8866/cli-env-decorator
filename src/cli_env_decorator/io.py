"""I/O utilities for handling terminal input/output."""

import os
import sys
from typing import Any, Optional

try:
    from .formatter import Formatter
except ImportError:
    from cli_env_decorator.formatter import Formatter


class IOManager:
    """Manages terminal input/output with color support."""

    def __init__(self, use_colors: bool = None):
        self.formatter = Formatter()
        self.use_colors = use_colors if use_colors is not None else self._supports_color()

    def _supports_color(self) -> bool:
        """Check if terminal supports color output."""
        # Check for forced color
        if os.getenv('FORCE_COLOR', '').lower() in ('1', 'true', 'yes'):
            return True
        
        # Check for disabled color
        if os.getenv('NO_COLOR', ''):
            return False
        
        # Check if we're in a TTY
        if not hasattr(sys.stdout, 'isatty') or not sys.stdout.isatty():
            return False
        
        # Check common TERM values
        term = os.getenv('TERM', '')
        if term in ('dumb', 'unknown', ''):
            return False
            
        return True

    def print(self, message: str, color: Optional[str] = None, end: str = '\n') -> None:
        """Print a message with optional color formatting.
        
        Args:
            message: The message to print
            color: Color name if colors are enabled
            end: String to append after message (default: newline)
        """
        if color and self.use_colors:
            formatted = self.formatter.colorize(message, color)
        else:
            formatted = message
        
        print(formatted, end=end, file=sys.stdout)

    def success(self, message: str) -> None:
        """Print a success message (green if colors enabled)."""
        self.print(message, color='green')

    def error(self, message: str) -> None:
        """Print an error message (red if colors enabled)."""
        self.print(message, color='red')

    def warning(self, message: str) -> None:
        """Print a warning message (yellow if colors enabled)."""
        self.print(message, color='yellow')

    def info(self, message: str) -> None:
        """Print an info message (blue if colors enabled)."""
        self.print(message, color='blue')

    def prompt(self, message: str, default: Optional[str] = None) -> str:
        """Prompt for user input.
        
        Args:
            message: Prompt message
            default: Default value if user just presses Enter
            
        Returns:
            User input string
        """
        if default is not None:
            prompt = f"{message} [{default}]: "
        else:
            prompt = f"{message}: "
            
        try:
            # Use input() with the prompt
            user_input = input(prompt)
            return user_input if user_input else (default or '')
        except (EOFError, KeyboardInterrupt):
            print()  # Newline after interruption
            return default or ''

    def confirm(self, message: str, default: bool = False) -> bool:
        """Prompt for yes/no confirmation.
        
        Args:
            message: Confirmation message
            default: Default value if user just presses Enter
            
        Returns:
            True for yes, False for no
        """
        suffix = 'Y/n' if default else 'y/N'
        response = self.prompt(f"{message} ({suffix})", default='y' if default else 'n')
        return response.lower().startswith('y')

    def clear(self) -> None:
        """Clear the terminal screen."""
        os.system('cls' if os.name == 'nt' else 'clear')

    def get_terminal_size(self) -> tuple[int, int]:
        """Get current terminal dimensions.
        
        Returns:
            Tuple of (width, height)
        """
        try:
            import shutil
            size = shutil.get_terminal_size()
            return size.columns, size.lines
        except Exception:
            return 80, 24  # Fallback to standard size

    def truncate_text(self, text: str, max_length: int, suffix: str = '...') -> str:
        """Truncate text to fit within max_length.
        
        Args:
            text: Text to truncate
            max_length: Maximum length
            suffix: Suffix to add if truncated
            
        Returns:
            Truncated text
        """
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix

    def format_table(self, headers: list[str], rows: list[list[Any]],
                    column_widths: Optional[list[int]] = None) -> str:
        """Format data as a table.
        
        Args:
            headers: List of column headers
            rows: List of rows with column data
            column_widths: Optional list of column widths
            
        Returns:
            Formatted table string
        """
        if not rows:
            return ''
            
        # Determine column widths
        if column_widths is None:
            column_widths = []
            for i, header in enumerate(headers):
                max_width = len(str(header))
                for row in rows:
                    if i < len(row):
                        max_width = max(max_width, len(str(row[i])))
                column_widths.append(min(max_width, 50))  # Cap at 50 chars
        
        # Build table
        lines = []
        
        # Header
        header_line = ' | '.join(
            str(header).ljust(width)[:width]
            for header, width in zip(headers, column_widths)
        )
        lines.append(header_line)
        lines.append('-' * len(header_line))
        
        # Data rows
        for row in rows:
            row_line = ' | '.join(
                str(cell).ljust(width)[:width]
                for cell, width in zip(row, column_widths)
            )
            lines.append(row_line)
        
        return '\n'.join(lines)

    def show_spinner(self, message: str = 'Loading...') -> None:
        """Show a spinner animation (context manager usage recommended).
        
        Args:
            message: Message to display with spinner
        """
        # This is a placeholder for future spinner implementation
        # Could use libraries like yaspin or implement simple animation
        pass