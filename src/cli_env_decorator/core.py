"""Core functionality for the CLI environment decorator."""

import atexit
import os
from pathlib import Path
from typing import Dict, List, Optional, Union

from cli_env_decorator.banner import Banner
from cli_env_decorator.config import Config
from cli_env_decorator.decorator import EnvDecorator
from cli_env_decorator.exceptions import ConfigError, EnvLoadError
from cli_env_decorator.formatter import get_formatter
from cli_env_decorator.io import IOHandler
from cli_env_decorator.loader import CompositeEnvSource, EnvLoader
from cli_env_decorator.renderer import Renderer
from cli_env_decorator.terminal import TerminalManager


class CliEnvDecorator:
    """Main class for the CLI environment decorator."""

    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """Initialize the CLI environment decorator.

        Args:
            config_path: Optional path to a configuration file.
        """
        self.config = Config.load(config_path)
        self.io_handler = IOHandler()
        self.terminal_manager = TerminalManager(self.io_handler)
        self.renderer = Renderer(self.terminal_manager, self.config)
        self.env_source: Optional[CompositeEnvSource] = None
        self._active = False
        self._decorator: Optional[EnvDecorator] = None
        self._cleanup_registered = False

    def load_environment(self, file_path: Optional[Union[str, Path]] = None) -> None:
        """Load environment variables from a file.

        Args:
            file_path: Path to the environment file. If not provided,
                      uses the path from the configuration.
        """
        if file_path is None:
            if self.config.env_file:
                file_path = self.config.env_file
            else:
                raise EnvLoadError(
                    "No environment file specified in configuration or as argument"
                )

        try:
            EnvLoader.load_file(file_path)
            # Initialize the composite source after loading the file
            self.env_source = CompositeEnvSource(file_path)
        except Exception as e:
            raise EnvLoadError(f"Failed to load environment from {file_path}: {e}")

    def _register_cleanup(self) -> None:
        """Register cleanup function to be called on exit."""
        if not self._cleanup_registered:
            atexit.register(self._cleanup)
            self._cleanup_registered = True

    def _cleanup(self) -> None:
        """Clean up resources and restore terminal state."""
        if self._active and self._decorator:
            self._decorator.restore()
            self._active = False

    def start(self, env_file: Optional[Union[str, Path]] = None) -> None:
        """Start the environment decorator.

        Args:
            env_file: Optional path to the environment file.
                      If not provided, uses the path from the configuration.
        """
        if self._active:
            return

        # Load environment if a file is specified
        if env_file or self.config.env_file:
            file_to_load = env_file or self.config.env_file
            self.load_environment(file_to_load)

        self._register_cleanup()
        self._decorator = EnvDecorator(self.config, self.env_source)
        self._decorator.start()
        self._active = True

    def stop(self) -> None:
        """Stop the environment decorator and restore the terminal."""
        if self._active and self._decorator:
            self._decorator.restore()
            self._active = False

    def display_banner(self) -> None:
        """Display a banner with environment information."""
        if not self.env_source and self.config.env_file:
            # If no source is loaded but a file is configured, load it
            self.load_environment()
        
        if not self.env_source:
            raise EnvLoadError(
                "No environment loaded. Call load_environment() or ensure env_file is configured."
            )
        
        banner = Banner(self.config, self.env_source)
        self.io_handler.write(banner.render())

    def list_env_vars(self, group: Optional[str] = None) -> None:
        """List available environment variables.

        Args:
            group: Optional group to filter variables (e.g., 'ConnectionStrings').
        """
        if not self.env_source and self.config.env_file:
            # If no source is loaded but a file is configured, load it
            self.load_environment()

        if not self.env_source:
            raise EnvLoadError(
                "No environment loaded. Call load_environment() or ensure env_file is configured."
            )

        env_vars = self.env_source.as_dict()
        if not env_vars:
            self.io_handler.write("No environment variables found.")
            return

        # Group variables if a group is specified
        if group:
            grouped = {
                k: v
                for k, v in env_vars.items()
                if k.startswith(f"{group}:")
            }
            if not grouped:
                self.io_handler.write(f"No variables found for group '{group}'.")
                return
            env_vars = grouped

        # Sort variables by key
        sorted_vars = dict(sorted(env_vars.items()))

        # Format and display
        formatter = get_formatter(self.config.format)
        formatted = formatter.format_list(sorted_vars)
        self.io_handler.write(formatted)

    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()
