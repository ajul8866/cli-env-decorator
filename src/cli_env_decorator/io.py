"""Input/Output management utilities."""

import sys
from typing import Any, Dict, List, Optional

try:
    import colorama
    from colorama import Fore, Style
    colorama.init()
    HAS_COLOR = True
except ImportError:
    HAS_COLOR = False


class IOManager:
    """Manages input/output operations with color support."""

    def __init__(self, no_color: bool = False):
        self.no_color = no_color or not HAS_COLOR
    
    def _colorize(self, text: str, color: Optional[str] = None) -> str:
        """Apply color to text if available."""
        if self.no_color or not color or not HAS_COLOR:
            return text
        
        color_map = {
            'red': Fore.RED,
            'green': Fore.GREEN,
            'yellow': Fore.YELLOW,
            'blue': Fore.BLUE,
            'magenta': Fore.MAGENTA,
            'cyan': Fore.CYAN,
            'white': Fore.WHITE,
            'reset': Style.RESET_ALL,
        }
        
        color_code = color_map.get(color.lower(), '')
        if color_code:
            return f"{color_code}{text}{Style.RESET_ALL}"
        return text
    
    def print(self, text: str, color: Optional[str] = None, file: Any = None) -> None:
        """Print text with optional color."""
        if file is None:
            file = sys.stdout
        print(self._colorize(text, color), file=file)
    
    def print_error(self, message: str) -> None:
        """Print an error message."""
        self.print(f"ERROR: {message}", 'red', file=sys.stderr)
    
    def print_warning(self, message: str) -> None:
        """Print a warning message."""
        self.print(f"WARNING: {message}", 'yellow')
    
    def print_info(self, message: str) -> None:
        """Print an info message."""
        self.print(f"INFO: {message}", 'cyan')
    
    def print_success(self, message: str) -> None:
        """Print a success message."""
        self.print(f"SUCCESS: {message}", 'green')
    
    def get_input(self, prompt: str, color: Optional[str] = None) -> str:
        """Get user input with optional colored prompt."""
        colored_prompt = self._colorize(prompt, color)
        return input(colored_prompt)
    
    def confirm(self, prompt: str, default: bool = False) -> bool:
        """Get yes/no confirmation from user."""
        suffix = " [Y/n]" if default else " [y/N]"
        while True:
            response = self.get_input(prompt + suffix).strip().lower()
            if not response:
                return default
            if response in ['y', 'yes']:
                return True
            if response in ['n', 'no']:
                return False
            self.print_error("Please enter y/yes or n/no")
    
    def select_from_list(self, prompt: str, options: List[str], default: Optional[int] = None) -> int:
        """Select an option from a numbered list."""
        self.print_info("\nOptions:")
        for i, option in enumerate(options, 1):
            self.print(f"  {i}. {option}")
        
        while True:
            suffix = f" [1-{len(options)}]" if default is None else f" [1-{len(options)}, default={default}]"
            response = self.get_input(prompt + suffix).strip()
            
            if not response and default is not None:
                return default - 1
            
            try:
                choice = int(response)
                if 1 <= choice <= len(options):
                    return choice - 1
                else:
                    self.print_error(f"Please enter a number between 1 and {len(options)}")
            except ValueError:
                self.print_error("Please enter a valid number")
    
    def edit_text(self, prompt: str, initial_text: str = "") -> str:
        """Allow user to edit multiline text."""
        self.print_info(f"\n{prompt}")
        self.print_info("Enter text (Ctrl+D or Ctrl+Z+Enter to finish):")
        self.print_info("---")
        
        if initial_text:
            print(initial_text)
        
        lines = []
        try:
            while True:
                line = input()
                lines.append(line)
        except EOFError:
            pass
        
        self.print_info("---")
        return "\n".join(lines)
    
    def print_table(self, headers: List[str], rows: List[List[str]], 
                   colors: Optional[List[Optional[str]]] = None) -> None:
        """Print a formatted table."""
        if not rows:
            return
        
        # Calculate column widths
        col_widths = [len(h) for h in headers]
        for row in rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(str(cell)))
        
        # Print header
        header_row = " | ".join(f"{h:<{w}}" for h, w in zip(headers, col_widths))
        self.print(header_row, 'cyan')
        self.print("-" * len(header_row))
        
        # Print rows
        for i, row in enumerate(rows):
            color = colors[i] if colors and i < len(colors) else None
            row_str = " | ".join(f"{str(cell):<{w}}" for cell, w in zip(row, col_widths))
            self.print(row_str, color)
    
    def print_dict(self, data: Dict[str, Any], color: Optional[str] = None, 
                  indent: int = 0) -> None:
        """Print a dictionary with proper indentation."""
        for key, value in data.items():
            prefix = "  " * indent
            if isinstance(value, dict):
                self.print(f"{prefix}{key}:", color)
                self.print_dict(value, color, indent + 1)
            elif isinstance(value, list):
                self.print(f"{prefix}{key}:", color)
                for item in value:
                    self.print(f"{prefix}  - {item}", color)
            else:
                self.print(f"{prefix}{key}: {value}", color)
    
    def progress_bar(self, current: int, total: int, width: int = 50, 
                    label: str = "Progress") -> None:
        """Display a simple progress bar."""
        if total == 0:
            percent = 100
        else:
            percent = (current / total) * 100
        
        filled = int(width * current // total) if total > 0 else width
        bar = "\u2588" * filled + "\u2591" * (width - filled)
        
        print(f"\r{label}: |{bar}| {percent:.1f}% ({current}/{total})", end="", flush=True)
        
        if current >= total:
            print()  # New line when complete
