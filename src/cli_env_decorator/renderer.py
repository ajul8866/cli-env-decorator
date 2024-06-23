"""Footer rendering for terminal decoration."""
import os
from typing import Dict, List, Optional

from .terminal import Terminal
from .environment import EnvironmentProvider


class FooterRenderer:
    """Renders environment information as a footer in the terminal."""

    def __init__(
        self,
        env_provider: EnvironmentProvider,
        terminal: Optional[Terminal] = None,
        position: str = "bottom",
        style: str = "simple",
    ):
        """Initialize the footer renderer.

        Args:
            env_provider: Provider for environment variables
            terminal: Terminal instance for size calculations
            position: Where to render ('top' or 'bottom')
            style: Footer style ('simple', 'boxed', 'dashed')
        """
        self.env_provider = env_provider
        self.terminal = terminal or Terminal()
        self.position = position.lower()
        self.style = style.lower()
        self._cached_content: Optional[str] = None

    def get_content(self) -> str:
        """Generate the footer content based on environment variables.

        Returns:
            The formatted footer content
        """
        if self._cached_content is not None:
            return self._cached_content

        env_vars = self.env_provider.get_variables()
        lines: List[str] = []

        # Format each environment variable
        for key, value in env_vars.items():
            # Hide sensitive values
            if self._is_sensitive(key):
                value = "***"
            lines.append(f"{key}: {value}")

        # Add styling based on configured style
        if self.style == "boxed":
            lines = self._apply_box_style(lines)
        elif self.style == "dashed":
            lines = self._apply_dashed_style(lines)

        self._cached_content = "\n".join(lines)
        return self._cached_content

    def render(self) -> None:
        """Render the footer to the terminal."""
        content = self.get_content()
        terminal_height = self.terminal.get_height()
        content_lines = content.count("\n") + 1

        if self.position == "bottom":
            # Move cursor to bottom and print
            self._move_cursor_to_line(terminal_height - content_lines + 1)
            print(content)
        else:  # top
            # Save cursor, move to top, print, restore
            print("\033[s", end="")  # Save cursor
            print("\033[H", end="")  # Move to top-left
            print(content)
            print("\033[u", end="")  # Restore cursor

    def clear(self) -> None:
        """Clear the footer from the terminal."""
        if not self._cached_content:
            return

        content_lines = self._cached_content.count("\n") + 1
        terminal_height = self.terminal.get_height()

        if self.position == "bottom":
            self._move_cursor_to_line(terminal_height - content_lines + 1)
            # Clear lines
            for _ in range(content_lines):
                print("\033[K", end="")  # Clear line
                if _ < content_lines - 1:
                    print("\033[1B", end="")  # Move down one line
        else:  # top
            print("\033[s", end="")  # Save cursor
            print("\033[H", end="")  # Move to top-left
            # Clear lines
            for _ in range(content_lines):
                print("\033[K", end="")  # Clear line
                if _ < content_lines - 1:
                    print("\n", end="")  # Move to next line
            print("\033[u", end="")  # Restore cursor

    def _move_cursor_to_line(self, line: int) -> None:
        """Move cursor to specific line number."""
        print(f"\033[{line};0H", end="")

    def _is_sensitive(self, key: str) -> bool:
        """Check if a variable key indicates sensitive information."""
        sensitive_keywords = [
            "password",
            "secret",
            "token",
            "key",
            "credential",
            "auth",
        ]
        key_lower = key.lower()
        return any(keyword in key_lower for keyword in sensitive_keywords)

    def _apply_box_style(self, lines: List[str]) -> List[str]:
        """Apply box-style formatting to the content."""
        if not lines:
            return lines

        # Find the longest line
        max_len = max(len(line) for line in lines)
        padding = 2  # Space between content and borders
        box_width = max_len + padding * 2

        # Create top border
        border_line = "+" + "-" * (box_width - 2) + "+"
        box_lines = [border_line]

        # Add content with borders
        for line in lines:
            # Pad content to center it
            spaces = box_width - len(line) - 2
            left_spaces = spaces // 2
            right_spaces = spaces - left_spaces
            box_line = f"|{' ' * left_spaces}{line}{' ' * right_spaces}|"
            box_lines.append(box_line)

        # Add bottom border
        box_lines.append(border_line)
        return box_lines

    def _apply_dashed_style(self, lines: List[str]) -> List[str]:
        """Apply dashed-line formatting to the content."""
        if not lines:
            return lines

        # Find the longest line
        max_len = max(len(line) for line in lines)

        # Create dashed line
        dash_line = "-" * max_len

        # Combine dashes with content
        result = [dash_line]
        result.extend(lines)
        result.append(dash_line)
        return result

    def invalidate_cache(self) -> None:
        """Invalidate cached content to force regeneration."""
        self._cached_content = None

    def refresh(self) -> None:
        """Clear and re-render the footer with current environment variables."""
        self.clear()
        self.invalidate_cache()
        self.render()
