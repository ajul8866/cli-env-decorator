import os
import json
import yaml
from typing import Any, Dict, List, Optional, Tuple
from pathlib import Path

from .defaults import DEFAULT_DECORATOR_CONFIG


class ConfigFileError(Exception):
    """Base exception for config file related errors."""


class ConfigFileNotFoundError(ConfigFileError, FileNotFoundError):
    """Raised when the specified config file is not found."""


class ConfigFileParseError(ConfigFileError):
    """Raised when a config file cannot be parsed."""


class Config:
    """
    Manages configuration for the CLI environment decorator.
    Handles loading from files and merging with defaults.
    """

    def __init__(self, config_path: Optional[str] = None):
        """
        Initializes the configuration.

        Args:
            config_path: Optional path to a configuration file.
        """
        self._config_path = config_path
        self._data = self._load_config()

    @property
    def data(self) -> Dict[str, Any]:
        """The full configuration data dictionary."""
        return self._data

    def _load_config(self) -> Dict[str, Any]:
        """
        Loads configuration from the specified file, if it exists.
        Returns a merged configuration (user config + defaults).
        """
        user_config = {}
        if self._config_path:
            try:
                user_config = self._load_from_file(self._config_path)
            except ConfigFileNotFoundError:
                # If the user explicitly provides a path and it doesn't exist,
                # we should raise an error so they are aware.
                # If it's an auto-discovered path, we can silently fail.
                # For now, we assume all paths are explicit.
                raise
            except ConfigFileParseError:
                # Re-raise parsing errors as they indicate a problem with the file.
                raise

        return self._merge_configs(DEFAULT_DECORATOR_CONFIG, user_config)

    def _load_from_file(self, path: str) -> Dict[str, Any]:
        """
        Loads configuration data from a file path.
        Supports JSON and YAML formats.
        """
        config_path = Path(path)

        if not config_path.exists():
            raise ConfigFileNotFoundError(f"Configuration file not found: {path}")
        
        if not config_path.is_file():
            raise ConfigFileError(f"Configuration path is not a file: {path}")

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                if config_path.suffix.lower() in ['.yaml', '.yml']:
                    return yaml.safe_load(f) or {}
                elif config_path.suffix.lower() == '.json':
                    return json.load(f)
                else:
                    raise ConfigFileParseError(
                        f"Unsupported file format: {config_path.suffix}. "
                        "Supported formats are .json, .yaml, .yml"
                    )
        except yaml.YAMLError as e:
            raise ConfigFileParseError(f"Error parsing YAML file '{path}': {e}")
        except json.JSONDecodeError as e:
            raise ConfigFileParseError(f"Error parsing JSON file '{path}': {e}")
        except Exception as e:
            # Catch other potential I/O errors
            raise ConfigFileError(f"Could not read configuration file '{path}': {e}")

    def _merge_configs(
        self, base: Dict[str, Any], override: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Recursively merges two dictionaries.
        Values from `override` take precedence over values from `base`.
        """
        result = base.copy()
        for key, value in override.items():
            if (
                key in result
                and isinstance(result[key], dict)
                and isinstance(value, dict)
            ):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        return result

    def get(self, key: str, default: Any = None) -> Any:
        """Returns a configuration value by key, with an optional default."""
        keys = key.split('.')
        value = self._data
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

    def get_variable_config(self) -> Dict[str, Any]:
        """Returns the variable configuration section from the config."""
        return self.get('variables', {})

    def get_display_config(self) -> Dict[str, Any]:
        """Returns the display configuration section from the config."""
        return self.get('display', {})

    def get_env_file_path(self) -> Optional[str]:
        """Returns the path to the environment file from the config."""
        return self.get('env_file')

    def get_enabled_variable_keys(self) -> List[str]:
        """Returns the list of keys for variables that should be displayed."""
        var_config = self.get_variable_config()
        # 'include' can be a list or a dict with boolean values
        include_setting = var_config.get('include', [])
        if isinstance(include_setting, dict):
            return [key for key, is_enabled in include_setting.items() if is_enabled]
        if isinstance(include_setting, list):
            return include_setting
        return []

    def get_variable_format_string(self, key: str) -> str:
        """Returns the format string for a specific variable key."""
        var_config = self.get_variable_config()
        formats = var_config.get('format', {})
        return formats.get(key, "[key]: [value]") # Default format
    
    def get_all_variable_format_strings(self) -> Dict[str, str]:
        """Returns a dictionary of all custom format strings for variables."""
        var_config = self.get_variable_config()
        return var_config.get('format', {})

    def is_grouping_enabled(self) -> bool:
        """Checks if variable grouping (e.g., for .NET) is enabled."""
        return self.get('variables.grouping', False)
