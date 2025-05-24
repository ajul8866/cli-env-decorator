"""The main decorator functionality."""

import signal
import sys
import threading
import time
from typing import Dict, List, Optional

from cli_env_decorator.config import Config
from cli_env_decorator.exceptions import DecoratorError, EnvLoadError
from cli_env_decorator.formatter import get_formatter
from cli_env_decorator.io import IOHandler
from cli_env_decorator.loader import CompositeEnvSource
from cli_env_decorator.renderer import Renderer
from cli_env_decorator.terminal import TerminalManager


class EnvDecorator:
    """Manages the environment display as a terminal decorator."""

    def __init__(self, config: Config, env_source: Optional[CompositeEnvSource] = None):
        """Initialize the environment decorator.

        Args:
            config: Configuration settings.
            env_source: Source for environment variables, supporting file and os.environ.
        """
        self.config = config
        self.io_handler = IOHandler()
        self.terminal_manager = TerminalManager(self.io_handler)
        self.renderer = Renderer(self.terminal_manager, config)
        self.env_source = env_source
        self._running = False
        self._update_thread: Optional[threading.Thread] = None
        self._original_sigwinch: Optional[int] = None

    def _get_selected_env_vars(self) -> Dict[str, Optional[str]]:
        """Get the selected environment variables to display.

        Returns:
            Dictionary of environment variables to display.

        Raises:
            EnvLoadError: If environment variables cannot be loaded.
        """
        if not self.env_source:
            raise EnvLoadError("Environment source not initialized.")

        all_vars = self.env_source.as_dict()
        if not all_vars:
            return {}

        # If no keys are specified, show all loaded variables
        if not self.config.keys:
            return all_vars

        # Filter based on specified keys
        selected_vars: Dict[str, Optional[str]] = {}
        for key in self.config.keys:
            if key in self.env_source:
                selected_vars[key] = self.env_source[key]
            # Handle .NET-style nested keys
            elif ":" in key and key.split(":")[0] in self.env_source:
                selected_vars[key] = self.env_source.get(key)

        return selected_vars

    def _update_display(self) -> None:
        """Update the display with current environment variables."""
        try:
            env_vars = self._get_selected_env_vars()
            if env_vars:
                formatter = get_formatter(self.config.format)
                content = formatter.format(env_vars)
                self.renderer.render(content)
            else:
                self.renderer.clear()
        except Exception as e:
            # Don't crash the decorator, just log the error
            # In a real app, we'd use a proper logger
            pass

    def _periodic_update(self) -> None:
        """Periodically update the display."""
        while self._running:
            self._update_display()
            time.sleep(self.config.refresh_interval)

    def _handle_sigwinch(self, signum: int, frame) -> None:
        """Handle terminal resize signal."""
        self._update_display()
        if self._original_sigwinch:
            # Call the original handler if it exists
            if hasattr(signal, "signal"):
                signal.signal(signal.SIGWINCH, self._original_sigwinch)

    def start(self) -> None:
        """Start the environment decorator."""
        if self._running:
            return

        # Initialize terminal
        self.terminal_manager.initialize()

        # Register signal handler for terminal resize
        self._original_sigwinch = signal.getsignal(signal.SIGWINCH)
        signal.signal(signal.SIGWINCH, self._handle_sigwinch)

        # Initial update
        self._update_display()

        # Start periodic updates
        self._running = True
        self._update_thread = threading.Thread(target=self._periodic_update, daemon=True)
        self._update_thread.start()

    def stop(self) -> None:
        """Stop the environment decorator."""
        if not self._running:
            return

        self._running = False

        # Wait for the update thread to finish
        if self._update_thread and self._update_thread.is_alive():
            self._update_thread.join(timeout=1)

        # Restore original signal handler
        if self._original_sigwinch:
            signal.signal(signal.SIGWINCH, self._original_sigwinch)

    def restore(self) -> None:
        """Restore the original terminal state."""
        self.stop()
        self.renderer.clear()
        self.terminal_manager.restore()

    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.restore()
