"""Core functionality for CLI Environment Decorator.

This module contains the main decorator logic and coordination
between different components.
"""

import os
import sys
from typing import Optional, Dict, Any, List
from .config import Config
from .environment import EnvironmentManager
from .loader import EnvironmentLoader
from .formatter import ColorFormatter
from .renderer import Renderer
from .io import IOManager
from .terminal import TerminalManager
from .banner import BannerManager
from .exceptions import DecoratorError, EnvironmentError


class EnvironmentDecorator:
    """Main decorator class that coordinates environment display."""

    def __init__(self, config_path: Optional[str] = None, source_file: Optional[str] = None):
        """Initialize the environment decorator.
        
        Args:
            config_path: Path to configuration file
            source_file: Path to environment file
        """
        # Initialize managers
        self.env_manager = EnvironmentManager()
        self.terminal_manager = TerminalManager()
        self.io_manager = IOManager()
        
        # Initialize configuration
        self._load_config(config_path, source_file)
        
        # Initialize other components
        self.loader = EnvironmentLoader(self.config.get_source_file())
        self.formatter = ColorFormatter(self.config.get_color_scheme())
        self.renderer = Renderer(
            self.config.get_key_format(),
            self.config.get_value_format(),
            self.config.get_separator(),
            self.config.get_group_separator()
        )
        self.banner_manager = BannerManager(self.config, self.env_manager, self.io_manager, self.formatter)
        
        # Initialize display state
        self._display_variables = {}
        self._original_pdbhook = None

    def _load_config(self, config_path: Optional[str], source_file: Optional[str]) -> None:
        """Load configuration with source file override if provided.
        
        Args:
            config_path: Path to configuration file
            source_file: Override source file path
        """
        self.config = Config(config_path, self.env_manager)
        
        # Override source file if provided
        if source_file:
            self.config._config['source_file'] = source_file
            
            # Validate the overridden source file
            if not os.path.exists(source_file):
                raise DecoratorError(f"Source file not found: {source_file}")

    def load_environment(self) -> None:
        """Load environment variables from the configured source file."""
        try:
            env_data = self.loader.load()
            self.env_manager.set_variables(env_data)
            
            # Filter variables for display
            display_keys = self.config.get_display_keys()
            if display_keys:
                self._display_variables = {
                    key: self.env_manager.get_variable(key)
                    for key in display_keys
                    if self.env_manager.get_variable(key) is not None
                }
            else:
                # Display all loaded variables if no filter specified
                self._display_variables = self.env_manager.get_all_variables()
                
        except EnvironmentError as e:
            raise DecoratorError(f"Failed to load environment: {e}")

    def _setup_display_hook(self) -> None:
        """Setup display hooks for Python and IPython."""
        # Setup IPython display hook
        try:
            from IPython import get_ipython
            ipython = get_ipython()
            if ipython:
                ipython.events.register('post_run_cell', self._on_execute)
        except ImportError:
            pass
        
        # Setup sys.displayhook for standard Python
        self._original_pdbhook = sys.displayhook
        sys.displayhook = self._display_hook

    def _restore_display_hook(self) -> None:
        """Restore original display hooks."""
        # Restore IPython hook
        try:
            from IPython import get_ipython
            ipython = get_ipython()
            if ipython:
                try:
                    ipython.events.unregister('post_run_cell', self._on_execute)
                except (ValueError, AttributeError):
                    pass
        except ImportError:
            pass
        
        # Restore sys.displayhook
        if self._original_pdbhook:
            sys.displayhook = self._original_pdbhook
            self._original_pdbhook = None

    def _on_execute(self, result: Any) -> None:
        """Called after IPython cell execution."""
        self.display()

    def _display_hook(self, value: Any) -> None:
        """Custom display hook for standard Python REPL."""
        if value is not None:
            self._original_pdbhook(value)
            self.display()

    def display(self) -> None:
        """Display environment decoration."""
        if not self.config.is_enabled() or not self._display_variables:
            return
        
        try:
            # Get terminal dimensions
            terminal_info = self.terminal_manager.get_terminal_info()
            
            # Render decoration
            decoration = self.renderer.render(
                self._display_variables,
                terminal_info['width'],
                self.formatter
            )
            
            # Display decoration
            if decoration:
                self.io_manager.write_line("")
                self.io_manager.write_line(decoration)
                self.io_manager.write_line("")
                
        except Exception as e:
            self.io_manager.error(f"Error displaying decoration: {e}")

    def start(self) -> None:
        """Start the environment decorator."""
        try:
            # Load environment data
            self.load_environment()
            
            # Display banner if enabled
            if self.banner_manager.should_display():
                self.banner_manager.display_banner()
            
            # Setup display hooks
            self._setup_display_hook()
            
        except DecoratorError as e:
            self.io_manager.error(f"Failed to start decorator: {e}")
            sys.exit(1)

    def stop(self) -> None:
        """Stop the environment decorator and cleanup."""
        self._restore_display_hook()

    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()

    def get_variables(self) -> Dict[str, Any]:
        """Get current display variables.
        
        Returns:
            Dictionary of environment variables being displayed
        """
        return self._display_variables.copy()

    def update_variables(self, variables: Dict[str, Any]) -> None:
        """Update display variables.
        
        Args:
            variables: Dictionary of variables to update
        """
        self._display_variables.update(variables)
