"""Terminal-related utilities."""

import os
import shutil
from typing import Optional


def get_terminal_size() -> os.terminal_size:
    """Get the current terminal size.

    Returns:
        An os.terminal_size object.
    """
    return shutil.get_terminal_size((80, 24))


def is_interactive() -> bool:
    """Check if the terminal is interactive.

    Returns:
        True if the terminal is interactive, False otherwise.
    """
    return os.isatty(0) and os.isatty(1)


class TerminalFooter:
    """Manages the creation and display of a terminal footer."""

    def __init__(self, content: str, *, padding: int = 1) -> None:
        """Initialize the footer.

        Args:
            content: The string content to display in the footer.
            padding: Number of newlines to add before and after the content.
        """
        self.content = content
        self.padding = padding

    def render(self) -> str:
        """Render the footer as a string.

        Returns:
            The formatted footer string.
        """
        if not self.content:
            return ""
        padding_str = "\n" * self.padding
        return f"\n{padding_str}{self.content}{padding_str}"
