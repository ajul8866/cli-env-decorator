"""Configuration management for the CLI environment decorator."""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List, Union

from .exceptions import ConfigError
from .io import resolve_path, read_text_file

logger = logging.getLogger(__name__)

# Module-level caches for resolved paths and configs
_RESOLVED_PATH_CACHE: Dict[str, Path] = {}
_CONFIG_CACHE: Dict[str, Dict[str, Any]] = {}


def clear_caches() -> None:
    """Clear all module-level caches. Useful for tests or reinitialization."""
    global _RESOLVED_PATH_CACHE, _CONFIG_CACHE
    _RESOLVED_PATH_CACHE.clear()
    _CONFIG_CACHE.clear()


def find_config_path(
    start_path: Optional[Union[str, Path]] = None,
    config_name: str = ".env-decorator.json",
    search_upwards: bool = True,
    cache_key: Optional[str] = None,
) -> Optional[Path]:
    """Find the configuration file path."""
    if cache_key and cache_key in _RESOLVED_PATH_CACHE:
        return _RESOLVED_PATH_CACHE[cache_key]

    path = resolve_path(start_path) if start_path else Path.cwd()
    current_dir = path if path.is_dir() else path.parent

    # Search in current directory first
    config_file = current_dir / config_name
    if config_file.is_file():
        if cache_key:
            _RESOLVED_PATH_CACHE[cache_key] = config_file
        return config_file

    if not search_upwards:
        return None

    # Search upwards
    while current_dir != current_dir.parent:
        config_file = current_dir / config_name
        if config_file.is_file():
            if cache_key:
                _RESOLVED_PATH_CACHE[cache_key] = config_file
            return config_file
        current_dir = current_dir.parent

    return None


def load_config(
    config_path: Optional[Union[str, Path]] = None,
    config_name: str = ".env-decorator.json",
    use_cache: bool = True,
    cache_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Load configuration from file with caching."""
    # Use cache if available
    if use_cache and cache_key and cache_key in _CONFIG_CACHE:
        return _CONFIG_CACHE[cache_key]

    # Find the config file if not provided
    if config_path is None:
        config_path = find_config_path(config_name=config_name, cache_key=cache_key)
        if config_path is None:
            # Return empty config if no file found
            config_data = {}
            if use_cache and cache_key:
                _CONFIG_CACHE[cache_key] = config_data
            return config_data

    # Load and parse the config file
    try:
        config_content = read_text_file(config_path)
        config_data = json.loads(config_content)

        # Cache the result
        if use_cache and cache_key:
            _CONFIG_CACHE[cache_key] = config_data

        return config_data

    except Exception as e:
        raise ConfigError(f"Failed to load config from {config_path}: {e}")


def get_config_value(
    config: Dict[str, Any],
    key: str,
    default: Any = None,
    value_type: Optional[type] = None,
) -> Any:
    """Get a configuration value with type checking and default fallback."""
    if key not in config:
        return default

    value = config[key]

    # Type checking if specified
    if value_type is not None and not isinstance(value, value_type):
        logger.warning(
            f"Config value '{key}' expected type {value_type.__name__}, "
            f"got {type(value).__name__}. Using default."
        )
        return default

    return value


def get_env_file_paths(
    config: Dict[str, Any], base_dir: Optional[Path] = None
) -> List[Path]:
    """Get environment file paths from config."""
    env_files = get_config_value(config, "env_files", default=[".env"], value_type=list)
    if not isinstance(env_files, list):
        logger.warning("env_files should be a list, using default ['.env']")
        env_files = [".env"]

    paths = []
    for env_file in env_files:
        path = resolve_path(env_file, base_dir)
        if path and path.is_file():
            paths.append(path)
        else:
            logger.debug(f"Environment file not found: {path}")

    return paths


def get_display_variables(config: Dict[str, Any]) -> Dict[str, str]:
    """Get variables to display from config with grouping support."""
    display_vars = get_config_value(config, "display", default={}, value_type=dict)

    # Handle .NET style grouping (e.g., "ConnectionStrings:DefaultConnection")
    processed_vars = {}
    for key, display_name in display_vars.items():
        if ":" in key:
            # Convert .NET style grouping to nested dictionary lookup
            parts = key.split(":")
            if len(parts) == 2:
                processed_vars[key] = display_name
            else:
                logger.warning(
                    f"Unsupported grouping format in config key '{key}', using as-is"
                )
                processed_vars[key] = display_name
        else:
            processed_vars[key] = display_name

    return processed_vars


def get_format_options(config: Dict[str, Any]) -> Dict[str, Any]:
    """Get formatting options from config."""
    format_config = get_config_value(config, "format", default={}, value_type=dict)

    return {
        "style": get_config_value(
            format_config, "style", default="bg:#ansiblue fg:#ansigray"
        ),
        "padding": get_config_value(format_config, "padding", default="  "),
        "separator": get_config_value(format_config, "separator", default=" | "),
        "prefix": get_config_value(format_config, "prefix", default=""),
        "suffix": get_config_value(format_config, "suffix", default=""),
        "max_width": get_config_value(format_config, "max_width", default=120),
        "truncate": get_config_value(format_config, "truncate", default="...")
    }
