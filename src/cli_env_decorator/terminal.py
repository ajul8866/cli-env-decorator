import os
import shutil
from typing import Optional, Tuple


class TerminalInfo:
    """Utility class for getting terminal information."""
    
    @staticmethod
    def get_size() -> Tuple[int, int]:
        """Get terminal size (width, height)."""
        try:
            return shutil.get_terminal_size()
        except OSError:
            # Fallback for environments without terminal
            return (80, 24)
    
    @staticmethod
    def get_width() -> int:
        """Get terminal width."""
        return TerminalInfo.get_size()[0]
    
    @staticmethod
    def get_height() -> int:
        """Get terminal height."""
        return TerminalInfo.get_size()[1]
    
    @staticmethod
    def is_tty() -> bool:
        """Check if stdout is a TTY."""
        return hasattr(os.stdout, 'isatty') and os.stdout.isatty()
    
    @staticmethod
    def supports_color() -> bool:
        """Check if terminal supports colors."""
        if not TerminalInfo.is_tty():
            return False
        
        # Check common environment variables
        term = os.environ.get('TERM', '').lower()
        colorterm = os.environ.get('COLORTERM', '').lower()
        
        if colorterm in ('truecolor', '24bit'):
            return True
        
        if 'color' in term or term in ('xterm', 'xterm-256color', 'screen'):
            return True
        
        # Check for NO_COLOR environment variable
        if os.environ.get('NO_COLOR'):
            return False
        
        return True


def get_terminal_size(fallback: Tuple[int, int] = (80, 24)) -> Tuple[int, int]:
    """Get terminal size with fallback."""
    try:
        return shutil.get_terminal_size(fallback)
    except OSError:
        return fallback


def get_terminal_width(fallback: int = 80) -> int:
    """Get terminal width with fallback."""
    return get_terminal_size((fallback, 24))[0]


def get_terminal_height(fallback: int = 24) -> int:
    """Get terminal height with fallback."""
    return get_terminal_size((80, fallback))[1]
