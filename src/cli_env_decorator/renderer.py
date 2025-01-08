"""Rendering logic for the CLI environment decorator."""
import logging
from typing import Any, Dict, List, Optional, Tuple

from .config import DisplayConfig
from .environment import Environment
from .exceptions import RenderError
from .terminal import (
    colorize,
    get_terminal_width,
    strip_ansi_codes,
    truncate,
)

logger = logging.getLogger(__name__)


class TextSegment:
    """A segment of text with optional color styling."""

    __slots__ = ("text", "color")

    def __init__(self, text: str, color: Optional[str] = None):
        """
        Initialize a text segment.

        Args:
            text: The text content.
            color: The color name to apply to the text.
        """
        self.text = text
        self.color = color

    def render(self) -> str:
        """
        Render the segment with its color applied.

        Returns:
            The rendered text string.
        """
        return colorize(self.text, self.color) if self.color else self.text

    def length(self) -> int:
        """
        Get the display length of the segment's text.

        Returns:
            The number of visible characters.
        """
        return len(strip_ansi_codes(self.render()))


class DecoratorRenderer:
    """Renders the environment decoration based on configuration."""

    def __init__(self, config: DisplayConfig, env: Environment):
        """
        Initialize the renderer.

        Args:
            config: The display configuration.
            env: The environment object containing variables.
        """
        self.config = config
        self.env = env

    def render(self) -> str:
        """
        Render the complete decoration string.

        Returns:
            The formatted decoration string.

        Raises:
            RenderError: If rendering fails for any reason.
        """
        try:
            logger.debug("Starting decoration rendering.")
            variables = self._get_filtered_variables()
            logger.debug(f"Found {len(variables)} variables to display.")

            if not variables:
                logger.debug("No variables to display, returning empty string.")
                return ""

            term_width = get_terminal_width()
            logger.debug(f"Terminal width determined as: {term_width}")

            max_content_width = term_width - self._get_total_padding()
            pairs = self._format_variable_pairs(variables)
            content = self.config.separator.join(pairs)

            logger.debug(f"Formatted content (pre-truncation): '{content}'")
            content = truncate(content, max_content_width, self.config.ellipsis)
            logger.debug(f"Formatted content (post-truncation): '{content}'")

            return self._wrap_with_padding(content, term_width)

        except Exception as e:
            logger.error(f"Error during rendering: {e}")
            raise RenderError(f"Failed to render decoration: {e}") from e

    def _get_filtered_variables(self) -> Dict[str, Any]:
        """Get variables from the environment based on the display config."""
        if self.config.keys:
            return {k: self.env.get(k) for k in self.config.keys if self.env.has(k)}
        return self.env.to_dict()

    def _format_variable_pairs(self, variables: Dict[str, Any]) -> List[str]:
        """
        Format key-value pairs into string representations.

        Args:
            variables: The variables to format.

        Returns:
            A list of formatted "key=value" strings.
        """
        pairs = []
        for key, value in variables.items():
            if value is None:
                value_str = ""
            else:
                value_str = str(value)
            pairs.append(f"{key}={value_str}")
        return pairs

    def _wrap_with_padding(self, content: str, width: int) -> str:
        """
        Wrap the content with padding and alignment.

        Args:
            content: The main content string.
            width: The full terminal width.

        Returns:
            The final padded decoration string.
        """
        padding = " " * self.config.padding
        padded_content = f"{padding}{content}{padding}"
        return padded_content.center(width)

    def _get_total_padding(self) -> int:
        """Calculate the total horizontal padding."""
        return self.config.padding * 2
