"""Terminal utilities for getting terminal dimensions and cursor control."""

import os
import sys
import shutil
from typing import Tuple, Optional

from cli_env_decorator.exceptions import TerminalError


class TerminalController:
    """Provides methods for interacting with the terminal."""

    @staticmethod
    def get_size() -> Tuple[int, int]:
        """Get the current terminal size (columns, rows).
        
        Returns:
            A tuple of (columns, rows)
            
        Raises:
            TerminalError: If terminal size cannot be determined
        """
        try:
            columns, rows = shutil.get_terminal_size()
            return columns, rows
        except (ValueError, OSError) as e:
            raise TerminalError(f"Could not determine terminal size: {e}")
    
    @staticmethod
    def move_cursor_up(lines: int = 1) -> None:
        """Move the cursor up by the specified number of lines.
        
        Args:
            lines: Number of lines to move up
            
        Raises:
            TerminalError: If cursor movement is not supported
        """
        if not sys.stdout.isatty():
            return
        
        try:
            # Check for terminal capabilities
            if hasattr(sys.stdout, 'write'):
                sys.stdout.write(f'\033[{lines}A')
                sys.stdout.flush()
        except (AttributeError, OSError) as e:
            raise TerminalError(f"Failed to move cursor: {e}")
    
    @staticmethod
    def clear_line() -> None:
        """Clear the current line from cursor position to the end.
        
        Raises:
            TerminalError: If line clearing is not supported
        """
        if not sys.stdout.isatty():
            return
        
        try:
            if hasattr(sys.stdout, 'write'):
                sys.stdout.write('\033[K')
                sys.stdout.flush()
        except (AttributeError, OSError) as e:
            raise TerminalError(f"Failed to clear line: {e}")
    
    @staticmethod
    def move_cursor_to_beginning() -> None:
        """Move the cursor to the beginning of the current line.
        
        Raises:
            TerminalError: If cursor movement is not supported
        """
        if not sys.stdout.isatty():
            return
        
        try:
            if hasattr(sys.stdout, 'write'):
                sys.stdout.write('\r')
                sys.stdout.flush()
        except (AttributeError, OSError) as e:
            raise TerminalError(f"Failed to move cursor: {e}")
    
    @staticmethod
    def hide_cursor() -> None:
        """Hide the terminal cursor.
        
        Raises:
            TerminalError: If cursor hiding is not supported
        """
        if not sys.stdout.isatty():
            return
        
        try:
            if hasattr(sys.stdout, 'write'):
                sys.stdout.write('\033[?25l')
                sys.stdout.flush()
        except (AttributeError, OSError) as e:
            raise TerminalError(f"Failed to hide cursor: {e}")
    
    @staticmethod
    def show_cursor() -> None:
        """Show the terminal cursor.
        
        Raises:
            TerminalError: If cursor showing is not supported
        """
        if not sys.stdout.isatty():
            return
        
        try:
            if hasattr(sys.stdout, 'write'):
                sys.stdout.write('\033[?25h')
                sys.stdout.flush()
        except (AttributeError, OSError) as e:
            raise TerminalError(f"Failed to show cursor: {e}")
    
    @staticmethod
    def supports_color() -> bool:
        """Check if the terminal supports ANSI color codes.
        
        Returns:
            True if colors are supported, False otherwise
        """
        # Check environment variables
        term = os.environ.get('TERM', '').lower()
        colorterm = os.environ.get('COLORTERM', '').lower()
        
        # Check for common color-supporting terminals
        if colorterm in ('truecolor', '24bit'):
            return True
        
        if any(color_term in term for color_term in ('xterm', 'screen', 'tmux', 'rxvt', 'konsole', 'gnome')):
            return True
        
        # Check for color-specific environment variables
        if os.environ.get('FORCE_COLOR') == '1':
            return True
        
        if os.environ.get('NO_COLOR') is not None:
            return False
        
        # Check if we're in a TTY
        return sys.stdout.isatty()
    
    @staticmethod
    def supports_unicode() -> bool:
        """Check if the terminal likely supports Unicode characters.
        
        Returns:
            True if Unicode is likely supported, False otherwise
        """
        # Default to True for most modern terminals
        # Could be enhanced with platform-specific checks if needed
        return True
