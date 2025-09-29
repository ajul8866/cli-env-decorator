"""Module for rendering environment variable decorations in the terminal.

The renderer takes formatted environment entries and a display style,
then produces the final string representation that will be printed to
the terminal. It orchestrates the formatting of each entry and the
construction of the final decoration block.
"""

from typing import Dict, List, Optional
from .models import EnvEntry
from .formatter import Formatter


class Renderer:
    """Renders environment variables into a formatted terminal decoration.

    This class is responsible for taking a list of environment entries and a
    configuration dictionary, and producing a ready-to-print string.
    It supports different styles for customization.

    Attributes:
        formatter: An instance of the Formatter class to handle the
                   styling of individual entries.
        style: A dictionary specifying the display style, including colors,
               padding, and border characters.
    """

    def __init__(self, style: Optional[Dict] = None):
        """Initializes the Renderer with a specific display style.

        Args:
            style: A dictionary to configure the appearance of the decoration.
                   If None, a default style is used. See defaults.py for the
                   structure of this dictionary.
        """
        self.formatter = Formatter()
        # Apply defaults if style is not provided
        self.style = style or {}

    def render(self, entries: List[EnvEntry]) -> str:
        """Renders a list of environment entries into a decoration string.

        The output consists of a top border, the formatted entries,
        and a bottom border. The style and formatting are determined by
        the configuration passed to the renderer.

        Args:
            entries: A list of EnvEntry objects to be displayed.

        Returns:
            A string containing the fully formatted decoration, ready for
            printing to the terminal.
        """
        if not entries:
            return ''  # Return an empty string if there are no entries to display

        lines = []
        # 1. Add the top border
        lines.append(self._render_border(self.style.get('border_char', '-')))

        # 2. Format and add each environment entry
        for entry in entries:
            lines.append(self.formatter.format(entry))

        # 3. Add the bottom border
        lines.append(self._render_border(self.style.get('border_char', '-')))

        # 4. Join all lines with newline characters
        return '\n'.join(lines)

    def _render_border(self, char: str) -> str:
        """Creates a border string for the decoration.

        The border length is determined by the 'width' setting in the
        renderer's style configuration.

        Args:
            char: The character to use for the border line.

        Returns:
            A string consisting of the border character repeated
            to the specified width.
        """
        width = self.style.get('width', 80)
        return char * width
