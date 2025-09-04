"""Terminal handling utilities for cli-env-decorator."""

import os
import sys
import signal
from typing import Optional
from .exceptions import TerminalError


class TerminalInfo:
    """Encapsulates information about the current terminal."""

    def __init__(self):
        self._is_tty: Optional[bool] = None
        self._size: Optional[tuple[int, int]] = None
        self._supports_color: Optional[bool] = None

    @property
    def is_tty(self) -> bool:
        """Check if we're running in a TTY."""
        if self._is_tty is None:
            self._is_tty = sys.stdout.isatty()
        return self._is_tty

    @property
    def size(self) -> tuple[int, int]:
        """Get the terminal size (width, height)."""
        if self._size is None:
            try:
                # Import here to avoid circular imports
                from .io import get_terminal_size
                self._size = get_terminal_size()
            except Exception:
                # Fallback to a reasonable default
                self._size = (80, 24)
        return self._size

    @property
    def supports_color(self) -> bool:
        """Check if the terminal supports color output."""
        if self._supports_color is None:
            if not self.is_tty:
                self._supports_color = False
            else:
                term = os.environ.get('TERM', '').lower()
                colorterm = os.environ.get('COLORTERM', '').lower()
                self._supports_color = (
                    'color' in term or
                    '256' in term or
                    colorterm in ('truecolor', '24bit')
                )
        return self._supports_color


class TerminalController:
    """Controls terminal state and signal handling."""

    def __init__(self):
        self.info = TerminalInfo()
        self._original_sigwinch = None
        self._resize_handlers = []

    def add_resize_handler(self, handler):
        """Add a callback for terminal resize events."""
        self._resize_handlers.append(handler)

    def _handle_resize(self, signum, frame):
        """Handle terminal resize signals."""
        # Invalidate cached size
        self.info._size = None
        # Notify all handlers
        for handler in self._resize_handlers:
            try:
                handler()
            except Exception:
                # Don't let one handler failure break others
                pass

    def setup_signal_handlers(self):
        """Setup signal handlers for terminal events."""
        if self._original_sigwinch is None:
            self._original_sigwinch = signal.getsignal(signal.SIGWINCH)
            signal.signal(signal.SIGWINCH, self._handle_resize)

    def restore_signal_handlers(self):
        """Restore original signal handlers."""
        if self._original_sigwinch is not None:
            signal.signal(signal.SIGWINCH, self._original_sigwinch)
            self._original_sigwinch = None

    def __enter__(self):
        self.setup_signal_handlers()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.restore_signal_handlers()


class EscapeSequences:
    """ANSI escape sequences for terminal formatting."""

    # Basic formatting
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    ITALIC = '\033[3m'
    UNDERLINE = '\033[4m'
    INVERSE = '\033[7m'
    HIDDEN = '\033[8m'
    STRIKETHROUGH = '\033[9m'

    # Colors (foreground)
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    DEFAULT = '\033[39m'

    # Colors (background)
    BG_BLACK = '\033[40m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'
    BG_DEFAULT = '\033[49m'

    # Cursor control
    CURSOR_UP = '\033[{n}A'
    CURSOR_DOWN = '\033[{n}B'
    CURSOR_RIGHT = '\033[{n}C'
    CURSOR_LEFT = '\033[{n}D'
    CURSOR_SAVE = '\033[s'
    CURSOR_RESTORE = '\033[u'
    CURSOR_HIDE = '\033[?25l'
    CURSOR_SHOW = '\033[?25h'

    # Screen control
    CLEAR_SCREEN = '\033[2J'
    CLEAR_LINE = '\033[K'
    CLEAR_LINE_END = '\033[K'
    CLEAR_LINE_START = '\033[1K'

    # Scrolling
    SCROLL_UP = '\033[{n}S'
    SCROLL_DOWN = '\033[{n}T'

    @staticmethod
    def color_code(r: int, g: int, b: int) -> str:
        """Generate a 24-bit color escape sequence."""
        return f'\033[38;2;{r};{g};{b}m'

    @staticmethod
    def bg_color_code(r: int, g: int, b: int) -> str:
        """Generate a 24-bit background color escape sequence."""
        return f'\033[48;2;{r};{g};{b}m'

    @staticmethod
    def format_text(text: str, *sequences: str) -> str:
        """Apply multiple formatting sequences to text."""
        if not sequences:
            return text
        return f"{''.join(sequences)}{text}{EscapeSequences.RESET}"


class TTYDetector:
    """Enhanced TTY detection with common program detection."""

    # Common programs that don't handle ANSI codes well
    PROBLEMATIC_PROGRAMS = {
        'less',
        'more',
        'most',
        'cat',
        'grep',
        'egrep',
        'fgrep',
        'head',
        'tail',
        'sed',
        'awk',
        'vim',
        'vi',
        'emacs',
        'nano',
    }

    @classmethod
    def is_safe_for_ansi(cls) -> bool:
        """Check if it's safe to output ANSI codes."""
        # Check if stdout is a TTY
        if not sys.stdout.isatty():
            return False

        # Check TERM variable
        term = os.environ.get('TERM', '').lower()
        if term in ('dumb', 'unknown', ''):
            return False

        # Check if we're being piped to a problematic program
        import shutil
        pager = os.environ.get('PAGER')
        if pager and any(prog in pager.lower() for prog in cls.PROBLEMATIC_PROGRAMS):
            return False

        # Check if NO_COLOR is set
        if os.environ.get('NO_COLOR'):
            return False

        # Default to safe
        return True


def get_terminal_info() -> TerminalInfo:
    """Get a singleton instance of TerminalInfo."""
    # Use a simple module-level cache
    if not hasattr(get_terminal_info, '_instance'):
        get_terminal_info._instance = TerminalInfo()
    return get_terminal_info._instance


def create_terminal_controller() -> TerminalController:
    """Create a new TerminalController instance."""
    return TerminalController()


# Global convenience functions
def is_tty() -> bool:
    """Check if we're running in a TTY."""
    return get_terminal_info().is_tty


def supports_color() -> bool:
    """Check if the terminal supports color."""
    return get_terminal_info().supports_color


def get_terminal_size() -> tuple[int, int]:
    """Get the terminal size (width, height)."""
    return get_terminal_info().size


def format_text(text: str, *sequences: str) -> str:
    """Format text with escape sequences if it's safe to do so."""
    if TTYDetector.is_safe_for_ansi():
        return EscapeSequences.format_text(text, *sequences)
    return text
