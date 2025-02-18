"""Terminal utilities and TUI components."""

import os
import sys
from typing import Optional, Dict, Any, Tuple


class TerminalInfo:
    """Get information about the terminal."""

    @staticmethod
    def get_size() -> Tuple[int, int]:
        """Get terminal size (rows, cols)."""
        try:
            return os.get_terminal_size()
        except OSError:
            return (24, 80)  # Default size

    @staticmethod
    def get_position() -> Optional[Tuple[int, int]]:
        """Get current cursor position."""
        if not sys.stdout.isatty():
            return None
        
        import sys
        old_settings = termios.tcgetattr(sys.stdin.fileno())
        try:
            import termios
            import tty
            tty.setraw(sys.stdin.fileno())
            sys.stdout.write("\033[6n")
            sys.stdout.flush()
            
            response = ''
            while True:
                char = sys.stdin.read(1)
                if char == 'R':
                    break
                response += char
            
            if response.startswith('\033['):
                coords = response[2:].split(';')
                if len(coords) == 2:
                    return (int(coords[0]), int(coords[1]))
        except:
            pass
        finally:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_settings)
        
        return None

    @staticmethod
    def supports_color() -> bool:
        """Check if terminal supports color."""
        if not sys.stdout.isatty():
            return False
        
        term = os.environ.get('TERM', '').lower()
        if 'color' in term or term in ('xterm', 'xterm-256color', 'screen'):
            return True
        
        if os.environ.get('COLORTERM'):
            return True
        
        return False


class TUI:
    """Terminal User Interface utilities."""

    @staticmethod
    def clear_line() -> None:
        """Clear the current line."""
        sys.stdout.write('\r\033[K')
        sys.stdout.flush()

    @staticmethod
    def move_cursor(row: int = 0, col: int = 0) -> None:
        """Move cursor to position."""
        if row:
            sys.stdout.write(f"\033[{row}{'B' if row > 0 else 'A'}")
        if col:
            sys.stdout.write(f"\033[{col}{'C' if col > 0 else 'D'}")
        sys.stdout.flush()

    @staticmethod
    def save_cursor() -> None:
        """Save current cursor position."""
        sys.stdout.write('\033[s')
        sys.stdout.flush()

    @staticmethod
    def restore_cursor() -> None:
        """Restore saved cursor position."""
        sys.stdout.write('\033[u')
        sys.stdout.flush()

    @staticmethod
    def hide_cursor() -> None:
        """Hide the cursor."""
        sys.stdout.write('\033[?25l')
        sys.stdout.flush()

    @staticmethod
    def show_cursor() -> None:
        """Show the cursor."""
        sys.stdout.write('\033[?25h')
        sys.stdout.flush()

    @staticmethod
    def create_box(width: int, height: int, title: str = '') -> str:
        """Create a text box."""
        if width < 3 or height < 3:
            return ''
        
        lines = []
        
        # Top border
        top = '┌' + '─' * (width - 2) + '┐'
        if title:
            title_len = min(len(title), width - 4)
            start = (width - title_len - 2) // 2
            top = (
                '┌' + '─' * start +
                f' {title[:title_len]} ' +
                '─' * (width - start - title_len - 4) +
                '┐'
            )
        lines.append(top)
        
        # Middle
        for _ in range(height - 2):
            lines.append('│' + ' ' * (width - 2) + '│')
        
        # Bottom
        lines.append('└' + '─' * (width - 2) + '┐')
        
        return '\n'.join(lines)

    @staticmethod
    def progress_bar(current: int, total: int, width: int = 50,
                     prefix: str = '', suffix: str = '') -> str:
        """Create a progress bar."""
        if total == 0:
            percent = 100
        else:
            percent = min(100, (current / total) * 100)
        
        filled = int(width * percent // 100)
        bar = '█' * filled + '░' * (width - filled)
        
        parts = [prefix, f'[{bar}]', f'{percent:5.1f}%', suffix]
        return ' '.join(filter(None, parts))
