"""Provides the main decorator functionality for displaying environment variables."""

import os
import sys
import atexit
from typing import Optional, Callable, Dict, Any, List, Union
from functools import wraps
from contextlib import contextmanager

from cli_env_decorator.config import Config
from cli_env_decorator.core import EnvironmentManager
from cli_env_decorator.renderer import Renderer
from cli_env_decorator.terminal import TerminalController
from cli_env_decorator.exceptions import ConfigurationError, RenderingError
from cli_env_decorator.io import IOManager


class Decorator:
    """Main class for decorating terminal output with environment variables."""
    
    def __init__(self, config: Optional[Union[str, Config]] = None):
        """Initialize the decorator.
        
        Args:
            config: Configuration file path or Config instance
        """
        try:
            if isinstance(config, str):
                self.config = Config.from_file(config)
            elif config is None:
                self.config = Config()
            else:
                self.config = config
            
            self.env_manager = EnvironmentManager(self.config)
            self.renderer = Renderer(self.config)
            self.io_manager = IOManager()
            self._registered = False
            self._display_active = False
        except Exception as e:
            raise ConfigurationError(f"Failed to initialize decorator: {e}")
    
    def _register_cleanup(self) -> None:
        """Register cleanup function to be called at exit."""
        if not self._registered:
            atexit.register(self.cleanup)
            self._registered = True
    
    def display(self) -> None:
        """Display the environment variables in the terminal."""
        if self._display_active:
            return
            
        try:
            # Hide cursor temporarily
            TerminalController.hide_cursor()
            
            # Move cursor to bottom and render
            columns, rows = TerminalController.get_size()
            content = self.renderer.render()
            
            # Move cursor to the bottom of the terminal
            terminal_height = rows
            print('\033[{};0H'.format(terminal_height), end='')
            
            # Clear the lines we'll use
            for _ in range(len(content.split('\n'))):
                TerminalController.clear_line()
                print('\033[1B', end='')
            
            # Move back up and print the content
            for _ in range(len(content.split('\n'))):
                print('\033[1A', end='')
            
            print(content, end='', flush=True)
            
            # Move cursor back to where it was
            current_line = rows - len(content.split('\n'))
            print('\033[{};0H'.format(current_line), end='', flush=True)
            
            self._display_active = True
            self._register_cleanup()
        except Exception as e:
            # Make sure cursor is visible even if display fails
            TerminalController.show_cursor()
            raise RenderingError(f"Failed to display environment: {e}")
    
    def cleanup(self) -> None:
        """Clean up the display and restore terminal state."""
        if not self._display_active:
            return
            
        try:
            # Clear the decoration area
            columns, rows = TerminalController.get_size()
            content = self.renderer.render()
            line_count = len(content.split('\n'))
            
            # Move to the bottom and clear lines
            print('\033[{};0H'.format(rows), end='')
            for _ in range(line_count):
                TerminalController.clear_line()
                print('\033[1A', end='')
            TerminalController.clear_line()
            
            # Show cursor again
            TerminalController.show_cursor()
            
            self._display_active = False
        except Exception:
            # Ensure cursor is visible even if cleanup fails
            try:
                TerminalController.show_cursor()
            except Exception:
                pass
    
    def update(self, env_vars: Optional[Dict[str, str]] = None, config: Optional[Config] = None) -> None:
        """Update environment variables or configuration and refresh display.
        
        Args:
            env_vars: New environment variables to use
            config: New configuration to use
        """
        try:
            needs_refresh = False
            
            if env_vars is not None:
                self.env_manager.update_env_vars(env_vars)
                needs_refresh = True
            
            if config is not None:
                self.config = config
                self.renderer = Renderer(self.config)
                self.env_manager.config = config
                needs_refresh = True
            
            if needs_refresh and self._display_active:
                self.cleanup()
                self.display()
        except Exception as e:
            raise RenderingError(f"Failed to update display: {e}")
    
    @contextmanager
    def decorate(self):
        """Context manager for temporarily displaying decoration.
        
        Yields:
            None
        """
        try:
            self.display()
            yield
        finally:
            self.cleanup()
    
    def __call__(self, func: Callable) -> Callable:
        """Decorator function for wrapping other functions.
        
        Args:
            func: Function to wrap
            
        Returns:
            Wrapped function
        """
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                self.display()
                result = func(*args, **kwargs)
                return result
            finally:
                self.cleanup()
        
        return wrapper


# Global decorator instance for easy use
_global_decorator: Optional[Decorator] = None


def initialize_decorator(config: Optional[Union[str, Config]] = None) -> Decorator:
    """Initialize the global decorator instance.
    
    Args:
        config: Configuration for the decorator
        
    Returns:
        The initialized decorator instance
    """
    global _global_decorator
    _global_decorator = Decorator(config)
    return _global_decorator


def get_decorator() -> Decorator:
    """Get the global decorator instance, initializing if needed.
    
    Returns:
        The global decorator instance
        
    Raises:
        ConfigurationError: If decorator is not initialized
    """
    global _global_decorator
    if _global_decorator is None:
        _global_decorator = Decorator()
    return _global_decorator


def display_environment() -> None:
    """Display environment variables using the global decorator."""
    get_decorator().display()


def cleanup_environment() -> None:
    """Clean up the environment display using the global decorator."""
    global _global_decorator
    if _global_decorator is not None:
        _global_decorator.cleanup()


def with_env_decoration(config: Optional[Union[str, Config]] = None):
    """Decorator function for functions that want to show environment variables.
    
    Args:
        config: Configuration for the decorator
        
    Returns:
        Decorator function
    """
    def decorator(func: Callable) -> Callable:
        decorator_instance = Decorator(config)
        return decorator_instance(func)
    
    return decorator
