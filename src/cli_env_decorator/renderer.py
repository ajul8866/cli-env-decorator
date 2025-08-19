"""Footer rendering module."""

import shutil
from typing import Dict, List, Tuple

from .environment import EnvironmentManager
from .formatter import Formatter
from .models import EnvEntry


class FooterRenderer:
    """Renders the footer to display environment variables."""

    def __init__(self, formatter: Formatter) -> None:
        """Initialize the renderer with a specific formatter."""
        self.formatter = formatter

    def render(
        self,
        env_entries: List[EnvEntry],
        available_width: int | None = None,
    ) -> List[str]:
        """Render the footer lines for the given entries.

        Args:
            env_entries: The environment entries to display.
            available_width: The width of the terminal. If None, it's detected.

        Returns:
            A list of strings, where each string is a line for the footer.
        """
        if not env_entries:
            return []

        # 1. Determine terminal width for line breaking logic
        # If width is 0, treat as unbounded for simplicity.
        width = available_width if available_width is not None else shutil.get_terminal_size().columns
        if width <= 0:
            width = float('inf')

        # 2. Group entries by their category (decorator type)
        categories = self._group_by_category(env_entries)

        # 3. Render each category into formatted strings
        rendered_strings = []
        for category, entries in categories.items():
            formatted_entries = self.formatter.format_category(category, entries)
            for entry_str in formatted_entries:
                rendered_strings.append(entry_str)

        # 4. Wrap the rendered strings to fit within the terminal width
        # For simplicity, we assume the formatter returns strings that don't need further wrapping.
        # A more complex implementation would split long lines here.
        return rendered_strings

    def _group_by_category(self, env_entries: List[EnvEntry]) -> Dict[str, List[EnvEntry]]:
        """Group environment entries by their decorator/category."""
        categories: Dict[str, List[EnvEntry]] = {}
        for entry in env_entries:
            # The category is the part of the key before the first colon, or the key itself.
            category, _, subkey = entry.key.partition(":")
            if not subkey: # If no colon, it's a simple key-value pair
                category = "General"
            if category not in categories:
                categories[category] = []
            categories[category].append(entry)
        return categories
