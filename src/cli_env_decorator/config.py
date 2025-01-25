"""Configuration management for the CLI environment decorator.

This module handles loading and validating configuration from a file,
allowing users to customize which environment variables are displayed
and how they are formatted in the terminal decoration.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from cli_env_decorator.exceptions import ConfigError, ConfigFileNotFoundError


class Config:
    """Configuration class for the CLI environment decorator.

    Attributes:
        display_vars: A list of variable names/patterns to display.
        grouping_char: The character used for variable grouping (e.g., ':').
        file_path: The path to the source file for environment variables.
        format_string: The format string for the footer display.
        show_keys: Whether to show variable keys in the output.
        show_values: Whether to show variable values in the output.
        key_style: The style for rendering keys.
        value_style: The style for rendering values.
        footer_style: The style for the footer line.
        sort_keys: Whether to sort the displayed variables alphabetically.
    """

    DEFAULTS: Dict[str, Any] = {
        "display_vars": ["*"],
        "grouping_char": ":",
        "file_path": ".env",
        "format_string": "{key}={value}",
        "show_keys": True,
        "show_values": True,
        "key_style": {"color": "cyan", "bold": True},
        "value_style": {"color": "green"},
        "footer_style": {"color": "white", "dim": True},
        "sort_keys": False,
    }

    def __init__(self, config_path: Optional[Path] = None, **kwargs: Any) -> None:
        """Initialize the configuration.

        Args:
            config_path: Optional path to a configuration file.
            **kwargs: Additional configuration options to override defaults.
        """
        self._config_data: Dict[str, Any] = {}
        self._load_from_defaults()
        if config_path:
            self._load_from_file(config_path)
        self._load_from_kwargs(kwargs)
        self._validate()

    def _load_from_defaults(self) -> None:
        """Load default configuration values."""
        self._config_data = self.DEFAULTS.copy()

    def _load_from_file(self, config_path: Path) -> None:
        """Load configuration from a JSON or YAML file.

        Args:
            config_path: Path to the configuration file.

        Raises:
            ConfigFileNotFoundError: If the configuration file does not exist.
            ConfigError: If there's an error parsing the configuration file.
        """
        if not config_path.is_file():
            raise ConfigFileNotFoundError(f"Configuration file not found: {config_path}")

        try:
            with config_path.open("r", encoding="utf-8") as f:
                if config_path.suffix.lower() in [".yml", ".yaml"]:
                    try:
                        import yaml

                        file_data = yaml.safe_load(f) or {}
                    except ImportError as e:
                        raise ConfigError(
                            "PyYAML is required to load .yaml/.yml config files"
                        ) from e
                elif config_path.suffix.lower() == ".json":
                    file_data = json.load(f)
                else:
                    raise ConfigError(
                        f"Unsupported config file format: {config_path.suffix}"
                    )
            self._update_config(file_data)
        except (json.JSONDecodeError, yaml.YAMLError) as e:
            raise ConfigError(f"Error parsing configuration file: {config_path}") from e
        except Exception as e:
            raise ConfigError(
                f"An unexpected error occurred while loading config file {config_path}"
            ) from e

    def _load_from_kwargs(self, kwargs: Dict[str, Any]) -> None:
        """Update configuration from provided keyword arguments.

        Args:
            kwargs: Dictionary of configuration options.
        """
        self._update_config(kwargs)

    def _update_config(self, new_data: Dict[str, Any]) -> None:
        """Update the internal configuration dictionary with new data.

        Args:
            new_data: The new configuration data to merge.
        """
        for key, value in new_data.items():
            if key in self.DEFAULTS:
                if isinstance(self.DEFAULTS[key], dict) and isinstance(value, dict):
                    # Merge dictionaries for nested configs like styles
                    self._config_data[key].update(value)
                else:
                    self._config_data[key] = value
            else:
                # Allow for custom keys not in defaults, but don't validate them yet
                self._config_data[key] = value

    def _validate(self) -> None:
        """Validate the loaded configuration.

        Raises:
            ConfigError: If the configuration is invalid.
        """
        if not isinstance(self._config_data.get("display_vars"), list):
            raise ConfigError("'display_vars' must be a list of strings.")

        if not isinstance(self._config_data.get("grouping_char"), str):
            raise ConfigError("'grouping_char' must be a string.")

        if not isinstance(self._config_data.get("file_path"), str):
            raise ConfigError("'file_path' must be a string.")

        if not isinstance(self._config_data.get("format_string"), str):
            raise ConfigError("'format_string' must be a string.")

        for key in ["show_keys", "show_values", "sort_keys"]:
            if not isinstance(self._config_data.get(key), bool):
                raise ConfigError(f"'{key}' must be a boolean.")

        for style_key in ["key_style", "value_style", "footer_style"]:
            style = self._config_data.get(style_key)
            if not isinstance(style, dict):
                raise ConfigError(f"'{style_key}' must be a dictionary.")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value by key.

        Args:
            key: The configuration key.
            default: The default value if the key is not found.

        Returns:
            The configuration value.
        """
        return self._config_data.get(key, default)

    @property
    def display_vars(self) -> List[str]:
        """Get the list of variable patterns to display."""
        return self._config_data["display_vars"]

    @property
    def grouping_char(self) -> str:
        """Get the grouping character."""
        return self._config_data["grouping_char"]

    @property
    def file_path(self) -> Path:
        """Get the path to the environment file."""
        return Path(self._config_data["file_path"])

    @property
    def format_string(self) -> str:
        """Get the format string for displaying variables."""
        return self._config_data["format_string"]

    @property
    def show_keys(self) -> bool:
        """Check if keys should be displayed."""
        return self._config_data["show_keys"]

    @property
    def show_values(self) -> bool:
        """Check if values should be displayed."""
        return self._config_data["show_values"]

    @property
    def key_style(self) -> Dict[str, Any]:
        """Get the style for rendering keys."""
        return self._config_data["key_style"]

    @property
    def value_style(self) -> Dict[str, Any]:
        """Get the style for rendering values."""
        return self._config_data["value_style"]

    @property
    def footer_style(self) -> Dict[str, Any]:
        """Get the style for rendering the footer."""
        return self._config_data["footer_style"]

    @property
    def sort_keys(self) -> bool:
        """Check if keys should be sorted."""
        return self._config_data["sort_keys"]

    def should_display_var(self, key: str) -> bool:
        """Check if a variable should be displayed based on configuration.

        Args:
            key: The environment variable key.

        Returns:
            True if the variable should be displayed, False otherwise.
        """
        if "*" in self.display_vars:
            return True
        
        # Check for exact match
        if key in self.display_vars:
            return True
            
        # Support for .NET-style grouping (e.g., 'ConnectionStrings*')
        group_prefix = f"{key.split(self.grouping_char)[0]}{self.grouping_char}"
        if group_prefix in self.display_vars or any(pattern.endswith('*') and key.startswith(pattern.rstrip('*')) for pattern in self.display_vars):
            return True
            
        return False


def load_config(config_path: Optional[Path] = None, **kwargs: Any) -> Config:
    """Load configuration from file or environment variables.

    Args:
        config_path: Optional path to a configuration file.
        **kwargs: Additional configuration options to override defaults.

    Returns:
        A Config object.
    """
    # Allow overriding config path via environment variable
    if not config_path:
        env_config_path = os.getenv("CLI_DECORATOR_CONFIG")
        if env_config_path:
            config_path = Path(env_config_path)

    return Config(config_path=config_path, **kwargs)
