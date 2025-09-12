"""
Main decorator for the CLI environment display.
"""

import os
import sys
from pathlib import Path
from typing import Callable, Optional, List, Union, Dict, Any
from functools import wraps

from .banner import Banner
from .exceptions import CliEnvDecoratorError, ConfigurationError, FileOperationError
from .config import Config
from .loader import EnvironmentLoader
from .renderer import Renderer
from .io import IO
from .models import DisplayItem
from .defaults import DEFAULT_ENV_FILE, DEFAULT_CONFIG_FILE, DEFAULT_FILTER_KEYS
from .environment import get_environment_info


def display_env(
    env_file: Optional[Union[str, Path]] = DEFAULT_ENV_FILE,
    config_file: Optional[Union[str, Path]] = DEFAULT_CONFIG_FILE,
    filter_keys: Optional[List[str]] = DEFAULT_FILTER_KEYS,
    display_mode: str = "footer",  # 'footer' or 'banner'
    show_source: bool = True,
    width: Optional[int] = None,
    add_padding: bool = True,
    title: Optional[str] = None,
    color_enabled: Optional[bool] = None,
    group_separator: str = ":",
    show_timestamp: bool = False
):
    """
    Decorator to display environment variables in the terminal.

    Args:
        env_file: Path to the environment file (e.g., .env).
        config_file: Path to the configuration file.
        filter_keys: List of keys to display. If None or empty, display all.
        display_mode: How to display the environment info ('footer' or 'banner').
        show_source: Whether to display the source of the environment variables.
        width: Width of the display. If None, auto-detect.
        add_padding: Whether to add padding around the display.
        title: Custom title for the display.
        color_enabled: Whether to use colors. If None, auto-detect.
        group_separator: Separator for grouped keys (e.g., ':' for .NET style).
        show_timestamp: Whether to show a timestamp in the display.

    Returns:
        The decorated function.

    Raises:
        ConfigurationError: If configuration is invalid.
        FileOperationError: If files cannot be loaded.
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                # Load configuration
                config = Config.load_from_file(config_file) if config_file else Config()

                # Override config with decorator arguments
                config.apply_overrides({
                    "env_file": env_file,
                    "filter_keys": filter_keys,
                    "display_mode": display_mode,
                    "show_source": show_source,
                    "width": width,
                    "add_padding": add_padding,
                    "title": title,
                    "color_enabled": color_enabled,
                    "group_separator": group_separator,
                    "show_timestamp": show_timestamp
                })

                # Load environment
                loader = EnvironmentLoader(env_file)
                env_data = loader.load()

                # Prepare display data
                display_items = _prepare_display_items(env_data, config)

                # Render and display
                banner = Banner(
                    renderer=Renderer(config),
                    io=IO()
                )
                banner.show(display_items, config.display_mode)

                # Execute the original function
                return func(*args, **kwargs)

            except (ConfigurationError, FileOperationError) as e:
                print(f"Error in CLI environment decorator: {e}", file=sys.stderr)
                return func(*args, **kwargs)
            except Exception as e:
                print(f"Unexpected error in CLI environment decorator: {e}", file=sys.stderr)
                return func(*args, **kwargs)

        return wrapper
    return decorator


def _prepare_display_items(env_data: Dict[str, Any], config: Config) -> List[DisplayItem]:
    """
    Prepare display items from environment data and configuration.

    Args:
        env_data: Loaded environment data.
        config: Configuration object.

    Returns:
        List of display items.
    """
    items = []
    filter_keys = config.get("filter_keys", [])
    group_separator = config.get("group_separator", ":")
    show_source = config.get("show_source", True)

    # If no filter keys are specified, display all
    if not filter_keys:
        filter_keys = list(env_data.keys())

    for key in filter_keys:
        value = _get_nested_value(env_data, key, group_separator)
        if value is not None:
            source = "file" if key in env_data else "os"
            items.append(DisplayItem(key=key, value=value, source=source if show_source else None))

    # Add environment info
    env_info = get_environment_info()
    if env_info:
        items.append(DisplayItem(key="", value="", source=None, separator=""))  # Separator
        items.append(DisplayItem(key="Environment", value=env_info, source=None, separator=""))

    return items


def _get_nested_value(data: Dict[str, Any], key: str, separator: str = ":") -> Any:
    """
    Get nested value from dictionary using key with separator.

    Args:
        data: Dictionary to search.
        key: Key with separator (e.g., "ConnectionStrings:DefaultConnection").
        separator: Key separator.

    Returns:
        Value if found, None otherwise.
    """
    if separator in key:
        parts = key.split(separator)
        current = data
        for part in parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
        return current
    else:
        return data.get(key, None)
