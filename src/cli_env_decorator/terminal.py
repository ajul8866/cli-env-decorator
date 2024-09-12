"""Terminal decoration and management functionality."""

import sys
from typing import Dict, Optional

from .config import DecoratorConfig, ConfigLoader
from .defaults import DEFAULT_COLOR_SCHEME
from .exceptions import RenderingError
from .renderer import Renderer


class TerminalDecorator:
    """Manages terminal decoration with environment variables."""

    def __init__(self, config: Optional[DecoratorConfig] = None) -> None:
        self.config = config or ConfigLoader.load()
        self._renderer = Renderer(self.config)
        self._active = False

    def start(self) -> None:
        """Starts the terminal decoration."""
        if self._active:
            return

        try:
            # Validate terminal capabilities
            if not self._check_terminal_compatibility():
                raise RenderingError(
                    "Terminal is not compatible with decoration features"
                )

            self._active = True
            self._apply_decoration()
        except Exception as e:
            raise RenderingError(
                f"Failed to start terminal decoration: {str(e)}"
            ) from e

    def stop(self) -> None:
        """Stops the terminal decoration and cleans up."""
        if not self._active:
            return
        self._cleanup_decoration()
        self._active = False

    def refresh(self) -> None:
        """Refreshes the decoration with current environment values."""
        if not self._active:
            return
        try:
            self._apply_decoration()
        except Exception as e:
            raise RenderingError(
                f"Failed to refresh terminal decoration: {str(e)}"
            ) from e

    def _check_terminal_compatibility(self) -> bool:
        """Check if the current terminal supports decoration."""
        # Check if we're in a TTY
        if not sys.stdout.isatty():
            return False

        # Basic checks for terminal type
        term = sys.environ.get('TERM', '')
        if term in ['dumb', 'unknown']:
            return False

        return True

    def _apply_decoration(self) -> None:
        """Applies the current decoration configuration."""
        try:
            decoration = self._renderer.render()
            sys.stdout.write(decoration)
            sys.stdout.flush()
        except Exception as e:
            raise RenderingError(
                f"Failed to apply decoration: {str(e)}"
            ) from e

    def _cleanup_decoration(self) -> None:
        """Cleans up any applied decoration."""
        try:
            # Clear any existing decoration
            sys.stdout.write('\033[0m')  # Reset formatting
            sys.stdout.flush()
        except Exception as e:
            raise RenderingError(
                f"Failed to cleanup decoration: {str(e)}"
            ) from e

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
