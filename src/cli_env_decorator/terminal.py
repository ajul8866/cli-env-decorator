"""Terminal module for capturing and displaying output."""

import sys
from typing import Any

from .banner import print_banner
from .decorator import CommandDecorator
from .environment import EnvironmentManager
from .formatter import Formatter
from .io import IOManager
from .renderer import FooterRenderer
from .models import EnvEntry


class TerminalManager:
    """Manages terminal interaction, including command decoration."""

    def __init__(
        self,
        env_manager: EnvironmentManager,
        formatter: Formatter,
        io_manager: IOManager,
        display_keys: list[str] | None = None,
        display_all: bool = False,
    ) -> None:
        """Initialize the TerminalManager with necessary components."""
        self.env_manager = env_manager
        self.formatter = formatter
        self.io_manager = io_manager
        self.display_keys = display_keys
        self.display_all = display_all
        self._renderer = FooterRenderer(formatter=formatter)

    def run_command(self, command: str) -> int:
        """Execute a command and decorate its output with an environment footer."""
        if not command:
            self.io_manager.error("No command provided.")
            return 1

        try:
            with CommandDecorator() as decorator:
                self._execute_and_decorate(decorator, command)
                return 0
        except Exception as e:
            self.io_manager.error(f"An unexpected error occurred: {e}")
            return 1

    def _execute_and_decorate(self, decorator: CommandDecorator, command: str) -> None:
        """Execute the command and apply the decoration."""
        # Determine which entries to display
        if self.display_all:
            entries_to_display = self.env_manager.get_all_entries()
        else:
            # Default to an empty list if no keys are specified, showing nothing.
            keys_to_display = self.display_keys if self.display_keys is not None else []
            entries_to_display = [
                EnvEntry(key=key, value=self.env_manager.get(key, ""))
                for key in keys_to_display
            ]

        # Render the footer lines
        footer_lines = self._renderer.render(entries_to_display)

        # Set the footer on the decorator
        if footer_lines:
            decorator.set_footer(footer_lines)
        else:
            # No footer to display
            decorator.set_footer([])

        # Execute the command
        self.io_manager.info(f"Executing: {command}")
        sys.exit(command)

    def display_banner(self) -> None:
        """Display the application banner."""
        print_banner()
