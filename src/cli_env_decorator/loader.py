"""Environment variable loading utilities.

This module provides functions to load environment variables from various sources,
including .env files and .NET-style configuration files.
"""

from pathlib import Path
from typing import Dict, Any, Optional, List

from dotenv import dotenv_values, load_dotenv

from .exceptions import FileLoadError, InvalidConfigError
from .environment import EnvironmentManager
from .models import LoadedConfig
from .defaults import DEFAULT_ENCODING


def load_from_file(file_path: Path) -> Dict[str, str]:
    """Load environment variables from a specified file.

    Args:
        file_path: Path to the environment file.

    Returns:
        Dictionary of key-value pairs from the file.

    Raises:
        FileLoadError: If the file cannot be loaded.
    """
    if not file_path.is_file():
        raise FileLoadError(f"Environment file not found: {file_path}")

    try:
        # Use dotenv_values to read without modifying os.environ
        env_vars = dotenv_values(str(file_path), encoding=DEFAULT_ENCODING)
        # dotenv_values returns a dict with strings, but values can be None for empty lines
        return {k: v for k, v in env_vars.items() if v is not None}
    except Exception as e:
        raise FileLoadError(f"Failed to load environment file {file_path}: {e}")


def flatten_dotnet_config(config_dict: Dict[str, Any], parent_key: str = '', sep: str = ':') -> Dict[str, str]:
    """Flatten a nested dictionary into a .NET-style key-value mapping.

    Args:
        config_dict: The nested dictionary to flatten.
        parent_key: The parent key for nested items.
        sep: Separator for joining keys.

    Returns:
        Flattened dictionary with string keys and values.

    Raises:
        InvalidConfigError: If the structure is not as expected.
    """
    items = []
    for key, value in config_dict.items():
        new_key = f"{parent_key}{sep}{key}" if parent_key else key
        if isinstance(value, dict):
            items.extend(flatten_dotnet_config(value, new_key, sep).items())
        else:
            # Ensure all values are strings
            try:
                items.append((new_key, str(value)))
            except Exception as e:
                raise InvalidConfigError(f"Cannot convert value for key '{new_key}' to string: {e}")
    return dict(items)


def merge_configs(configs: List[Dict[str, str]]) -> Dict[str, str]:
    """Merge a list of configuration dictionaries.

    Args:
        configs: List of dictionaries to merge.

    Returns:
        Merged dictionary with later configs overriding earlier ones.
    """
    merged = {}
    for config in configs:
        merged.update(config)
    return merged


def apply_config_to_environment(env_manager: EnvironmentManager, config: Dict[str, str]) -> None:
    """Apply a configuration dictionary to the environment manager.

    Args:
        env_manager: Environment manager instance.
        config: Dictionary of key-value pairs to apply.
    """
    for key, value in config.items():
        env_manager.set_variable(key, value)


def load_and_apply_environment(env_file: Optional[Path] = None) -> LoadedConfig:
    """Load environment from .env file and apply it to the environment manager.

    Args:
        env_file: Optional path to .env file. If None, default locations are tried.

    Returns:
        LoadedConfig object with the loaded variables and the environment manager.

    Raises:
        FileLoadError: If the environment file cannot be loaded.
    """
    env_manager = EnvironmentManager()
    loaded_vars: Dict[str, str] = {}
    loaded_from_file = False

    if env_file:
        if not env_file.is_file():
            raise FileLoadError(f"Specified environment file not found: {env_file}")
        loaded_vars = load_from_file(env_file)
        loaded_from_file = True
    else:
        # Try to find and load a default .env file
        for default_path in [Path('.env'), Path('./.env')]:
            if default_path.is_file():
                loaded_vars = load_from_file(default_path)
                loaded_from_file = True
                break

    if loaded_from_file and loaded_vars:
        # Apply loaded variables to the environment
        load_dotenv(dotenv_path=env_file if env_file else None, override=True)
        # Update our manager with what was loaded
        apply_config_to_environment(env_manager, loaded_vars)

    return LoadedConfig(env_manager=env_manager, loaded_vars=loaded_vars)
