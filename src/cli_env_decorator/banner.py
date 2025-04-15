"""ASCII Art Banner generation and display module.

This module provides functionality to generate and display ASCII art banners
at the top of the terminal when enabled in configuration.
"""

import random
from typing import Dict, List, Optional
from .io import IOManager
from .formatter import ColorFormatter
from .exceptions import BannerError
from .config import Config
from .environment import EnvironmentManager


class BannerGenerator:
    """Generates ASCII art banners from text."""

    def __init__(self, width: int = 80, style: str = "standard"):
        """Initialize banner generator.
        
        Args:
            width: Maximum width for the banner
            style: Style of ASCII art (standard, block, or simple)
        """
        self.width = width
        self.style = style
        self._ascii_fonts = self._load_fonts()

    def _load_fonts(self) -> Dict[str, Dict[str, List[str]]]:
        """Load ASCII art fonts for each letter and number.
        
        Returns:
            Dictionary mapping font styles to character patterns
        """
        fonts = {
            "standard": {
                "A": ["  /\\  ", " /  \\ ", "/----\\", "|    |", "|    |"],
                "B": ["|----\\", "|    |", "|----/ ", "|    |", "|----/ "],
                "C": [" ----/", "|    ", "|    ", "|    ", " ----/"],
                "D": ["|---\\ ", "|   | ", "|   | ", "|   | ", "|---/ "],
                "E": ["|---- ", "|     ", "|---  ", "|     ", "|---- "],
                "H": ["|    |", "|    |", "|----| ", "|    |", "|    |"],
                "I": ["|---| ", "  |   ", "  |   ", "  |   ", "|---| "],
                "L": ["|     ", "|     ", "|     ", "|     ", "|---- "],
                "N": ["|   \\ ", "|\\  \\ ", "| \\ \\ ", "|  \\ |", "|   \\|"],
                "O": [" /\\ ", "/  \\ ", "|  | ", "\\  / ", " \\/  "],
                "R": ["|---\\ ", "|   | ", "|---/ ", "|   \\", "|    \\"],
                "T": ["-----", "  |  ", "  |  ", "  |  ", "  |  "],
                "V": ["\\    /", " \\  / ", "  \\//  ", "   /   ", "  /    "],
                "0": [" /\\ ", "/  \\ ", "|  | ", "\\  / ", " \\/  "],
                "1": [" | ", "|| ", " | ", " | ", " | "],
                "2": ["---- ", "    |", " --- ", "|    ", "---- "]
            }
        }
        
        # Add block style for uppercase letters
        block_style = {}
        for char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            block_style[char] = ["[" + char + "]"]
        fonts["block"] = block_style
        
        return fonts

    def _char_to_ascii(self, char: str) -> List[str]:
        """Convert a single character to ASCII art.
        
        Args:
            char: Single character to convert
            
        Returns:
            List of strings representing ASCII art lines for the character
        """
        char = char.upper()
        if self.style in self._ascii_fonts and char in self._ascii_fonts[self.style]:
            return self._ascii_fonts[self.style][char]
        return [char] if self.style == "simple" else [f"[{char}]"]

    def generate_banner(self, text: str) -> str:
        """Generate ASCII art banner from text.
        
        Args:
            text: Text to convert to ASCII art
            
        Returns:
            Multi-line string containing ASCII art
        """
        if not text:
            raise BannerError("Banner text cannot be empty")

        # Convert text to list of characters
        chars = list(text.replace(" ", ""))
        if not chars:
            raise BannerError("Banner must contain at least one alphanumeric character")

        # Get the height of the ASCII art (number of lines per character)
        first_char_ascii = self._char_to_ascii(chars[0])
        height = len(first_char_ascii)
        
        # Build each line of the banner
        lines = []
        for line_idx in range(height):
            line_parts = []
            for char in chars:
                char_ascii = self._char_to_ascii(char)
                # Ensure all characters have same height
                if len(char_ascii) != height:
                    # Pad or truncate to match height
                    if len(char_ascii) < height:
                        char_ascii.extend([" " * len(char_ascii[0])] * (height - len(char_ascii)))
                    else:
                        char_ascii = char_ascii[:height]
                line_parts.append(char_ascii[line_idx])
            
            # Join characters with spacing
            line = "  ".join(line_parts)
            
            # Truncate if too wide
            if len(line) > self.width:
                line = line[:self.width - 3] + "..."
            
            lines.append(line)

        # Add border if needed
        if self.style == "standard":
            border_len = min(max(len(line) for line in lines) + 4, self.width)
            border = "+" + "-" * (border_len - 2) + "+"
            
            # Center content within border
            centered_lines = []
            for line in lines:
                padding = (border_len - len(line) - 2) // 2
                centered_line = f"| {' ' * padding}{line}{' ' * (border_len - len(line) - padding - 2)} |"
                centered_lines.append(centered_line[:border_len])
            
            return f"{border}\n" + f"\n".join(centered_lines) + f"\n{border}"
        
        return "\n".join(lines)


class BannerManager:
    """Manages banner display and configuration."""

    def __init__(self, config: Config, env_manager: EnvironmentManager, 
                 io_manager: IOManager, color_formatter: ColorFormatter):
        """Initialize banner manager.
        
        Args:
            config: Configuration object
            env_manager: Environment manager for variable substitution
            io_manager: IO manager for terminal operations
            color_formatter: Color formatter for styling
        """
        self.config = config
        self.env_manager = env_manager
        self.io_manager = io_manager
        self.color_formatter = color_formatter
        self.generator = BannerGenerator(
            width=self.config.get_terminal_width(),
            style=self.config.get_banner_style()
        )

    def _substitute_variables(self, text: str) -> str:
        """Substitute environment variables in banner text.
        
        Args:
            text: Text with potential variable placeholders
            
        Returns:
            Text with variables substituted with actual values
        """
        try:
            import re
            pattern = r'\$\{([^}]+)\}'
            
            def replace_var(match):
                var_name = match.group(1)
                value = self.env_manager.get_variable(var_name)
                return str(value) if value is not None else match.group(0)
            
            return re.sub(pattern, replace_var, text)
        except Exception as e:
            self.io_manager.error(f"Warning: Variable substitution failed: {e}")
            return text

    def _get_random_message(self) -> str:
        """Get a random welcome message.
        
        Returns:
            Random welcome message string
        """
        messages = self.config.get_banner_messages()
        if messages:
            return random.choice(messages)
        return "Welcome"

    def should_display(self) -> bool:
        """Check if banner should be displayed based on configuration.
        
        Returns:
            True if banner should be displayed, False otherwise
        """
        return self.config.is_banner_enabled()

    def display_banner(self) -> None:
        """Display the ASCII art banner at the top of the terminal."""
        if not self.should_display():
            return

        try:
            # Get banner configuration
            banner_text = self.config.get_banner_text()
            if not banner_text:
                banner_text = self._get_random_message()
            
            # Substitute variables if enabled
            if self.config.get_banner_use_variables():
                banner_text = self._substitute_variables(banner_text)
            
            # Generate ASCII art
            ascii_art = self.generator.generate_banner(banner_text)
            
            # Apply color if configured
            if self.config.get_banner_color():
                color_method = getattr(self.color_formatter, self.config.get_banner_color(), None)
                if color_method:
                    ascii_art = "\n".join(color_method(line) for line in ascii_art.split("\n"))
            
            # Display banner with spacing
            self.io_manager.write_line("")
            self.io_manager.write_line(ascii_art)
            self.io_manager.write_line("")
            
        except BannerError as e:
            self.io_manager.error(f"Banner generation error: {e}")
        except Exception as e:
            self.io_manager.error(f"Unexpected error displaying banner: {e}")
