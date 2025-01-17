"""Configuration management for CLI environment decorator."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from cli_env_decorator.exceptions import ConfigError


class Config:
    """Manages configuration for the CLI environment decorator."""

    # Default configuration values
    DEFAULT_CONFIG = {
        "env_file": ".env",
        "prefix": "CLI_ENV_DECORATOR",
        "group_separator": ":",
        "max_key_length": 30,
        "max_value_length": 50,
        "show_empty": False,
        "date_format": "%Y-%m-%d %H:%M:%S",
        "colors": {
            "key": "cyan",
            "value": "green",
            "separator": "white",
            "border": "blue",
            "title": "yellow",
            "timestamp": "magenta",
        },
        "layout": {
            "style": "bordered",
            "position": "bottom",
            "padding": 1,
            "margin": 0,
        },
        "display_keys": [],
        "exclude_keys": [],
        "groups": {
            "ConnectionStrings": ["DefaultConnection", "Redis"],
            "AppSettings": ["LogLevel", "Environment"],
        },
    }

    def __init__(self, config_file: Optional[Union[str, Path]] = None):
        """Initialize the configuration.

        Args:
            config_file: Path to configuration file
        """
        self._config = self.DEFAULT_CONFIG.copy()
        self._config_file = config_file

        # Load configuration from file if specified
        if config_file:
            self._load_from_file(config_file)

        # Override with environment variables
        self._load_from_env()

    def _load_from_file(self, config_file: Union[str, Path]) -> None:
        """Load configuration from a file.

        Args:
            config_file: Path to configuration file

        Raises:
            ConfigError: If configuration file cannot be loaded
        """
        config_path = Path(config_file)

        if not config_path.exists():
            raise ConfigError(f"Configuration file not found: {config_path}")

        try:
            if config_path.suffix.lower() in [".yaml", ".yml"]:
                self._load_yaml(config_path)
            elif config_path.suffix.lower() == ".json":
                self._load_json(config_path)
            elif config_path.suffix.lower() == ".toml":
                self._load_toml(config_path)
            else:
                raise ConfigError(
                    f"Unsupported configuration file format: {config_path.suffix}"
                )
        except Exception as e:
            raise ConfigError(f"Error loading configuration from {config_path}: {e}")

    def _load_yaml(self, config_path: Path) -> None:
        """Load configuration from a YAML file.

        Args:
            config_path: Path to YAML configuration file

        Raises:
            ConfigError: If PyYAML is not installed or file cannot be parsed
        """
        try:
            import yaml

            with open(config_path, "r") as f:
                file_config = yaml.safe_load(f) or {}
            self._merge_config(file_config)
        except ImportError:
            raise ConfigError(
                "PyYAML is required to load YAML configuration files. "
                "Install it with: pip install PyYAML"
            )
        except Exception as e:
            raise ConfigError(f"Error parsing YAML configuration: {e}")

    def _load_json(self, config_path: Path) -> None:
        """Load configuration from a JSON file.

        Args:
            config_path: Path to JSON configuration file

        Raises:
            ConfigError: If file cannot be parsed
        """
        import json

        try:
            with open(config_path, "r") as f:
                file_config = json.load(f)
            self._merge_config(file_config)
        except json.JSONDecodeError as e:
            raise ConfigError(f"Error parsing JSON configuration: {e}")
        except Exception as e:
            raise ConfigError(f"Error reading JSON configuration: {e}")

    def _load_toml(self, config_path: Path) -> None:
        """Load configuration from a TOML file.

        Args:
            config_path: Path to TOML configuration file

        Raises:
            ConfigError: If file cannot be parsed
        """
        try:
            import tomllib
        except ImportError:
            try:
                import tomli as tomllib
            except ImportError:
                raise ConfigError(
                    "tomllib (Python 3.11+) or tomli is required to load TOML "
                    "configuration files. Install tomli with: pip install tomli"
                )

        try:
            with open(config_path, "rb") as f:
                file_config = tomllib.load(f)
            self._merge_config(file_config)
        except Exception as e:
            raise ConfigError(f"Error parsing TOML configuration: {e}")

    def _load_from_env(self) -> None:
        """Load configuration from environment variables."""
        prefix = self._config.get("prefix", "CLI_ENV_DECORATOR")
        prefix = f"{prefix}_" if not prefix.endswith("_") else prefix

        # Map environment variables to config keys
        env_mappings = {
            f"{prefix}ENV_FILE": "env_file",
            f"{prefix}GROUP_SEPARATOR": "group_separator",
            f"{prefix}MAX_KEY_LENGTH": "max_key_length",
            f"{prefix}MAX_VALUE_LENGTH": "max_value_length",
            f"{prefix}SHOW_EMPTY": "show_empty",
            f"{prefix}DATE_FORMAT": "date_format",
            f"{prefix}LAYOUT_STYLE": "layout.style",
            f"{prefix}LAYOUT_POSITION": "layout.position",
            f"{prefix}LAYOUT_PADDING": "layout.padding",
            f"{prefix}LAYOUT_MARGIN": "layout.margin",
        }

        for env_var, config_key in env_mappings.items():
            value = os.environ.get(env_var)
            if value is not None:
                self._set_nested_value(config_key, self._convert_env_value(value))

        # Handle color environment variables
        for color_key in self._config.get("colors", {}):
            env_var = f"{prefix}COLOR_{color_key.upper()}"
            value = os.environ.get(env_var)
            if value is not None:
                self._config["colors"][color_key] = value

        # Handle display_keys and exclude_keys (comma-separated)
        display_keys = os.environ.get(f"{prefix}DISPLAY_KEYS")
        if display_keys:
            self._config["display_keys"] = [
                key.strip() for key in display_keys.split(",") if key.strip()
            ]

        exclude_keys = os.environ.get(f"{prefix}EXCLUDE_KEYS")
        if exclude_keys:
            self._config["exclude_keys"] = [
                key.strip() for key in exclude_keys.split(",") if key.strip()
            ]

    def _set_nested_value(self, key_path: str, value: Any) -> None:
        """Set a nested configuration value.

        Args:
            key_path: Dot-separated path to the key (e.g., "layout.style")
            value: Value to set
        """
        keys = key_path.split(".")
        current = self._config

        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]

        current[keys[-1]] = value

    def _convert_env_value(self, value: str) -> Union[str, int, bool]:
        """Convert a string value from environment to appropriate type.

        Args:
            value: String value from environment

        Returns:
            Converted value
        """
        # Try boolean conversion
        if value.lower() in ("true", "yes", "1"):
            return True
        elif value.lower() in ("false", "no", "0"):
            return False

        # Try integer conversion
        try:
            return int(value)
        except ValueError:
            pass

        # Return as string
        return value

    def _merge_config(self, file_config: Dict[str, Any]) -> None:
        """Merge file configuration with default configuration.

        Args:
            file_config: Configuration loaded from file
        """
        def merge_dict(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
            for key, value in override.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    base[key] = merge_dict(base[key], value)
                else:
                    base[key] = value
            return base

        self._config = merge_dict(self._config, file_config)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value.

        Args:
            key: Configuration key (supports dot notation for nested keys)
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split(".")
        current = self._config

        for k in keys:
            if k in current:
                current = current[k]
            else:
                return default

        return current

    def get_colors(self) -> Dict[str, str]:
        """Get color configuration.

        Returns:
            Dictionary of color settings
        """
        return self._config.get("colors", {})

    def get_layout(self) -> Dict[str, Any]:
        """Get layout configuration.

        Returns:
            Dictionary of layout settings
        """
        return self._config.get("layout", {})

    def get_groups(self) -> Dict[str, List[str]]:
        """Get groups configuration.

        Returns:
            Dictionary of group settings
        """
        return self._config.get("groups", {})

    def get_display_keys(self) -> List[str]:
        """Get list of keys to display.

        Returns:
            List of keys to display
        """
        return self._config.get("display_keys", [])

    def get_exclude_keys(self) -> List[str]:
        """Get list of keys to exclude.

        Returns:
            List of keys to exclude
        """
        return self._config.get("exclude_keys", [])

    def should_show_empty(self) -> bool:
        """Check if empty values should be shown.

        Returns:
            True if empty values should be shown
        """
        return self._config.get("show_empty", False)

    def get_env_file(self) -> str:
        """Get the environment file path.

        Returns:
            Path to environment file
        """
        return self._config.get("env_file", ".env")

    def get_group_separator(self) -> str:
        """Get the group separator character.

        Returns:
            Group separator character
        """
        return self._config.get("group_separator", ":")

    def get_max_key_length(self) -> int:
        """Get maximum key length.

        Returns:
            Maximum key length
        """
        return self._config.get("max_key_length", 30)

    def get_max_value_length(self) -> int:
        """Get maximum value length.

        Returns:
            Maximum value length
        """
        return self._config.get("max_value_length", 50)

    def get_date_format(self) -> str:
        """Get date format string.

        Returns:
            Date format string
        """
        return self._config.get("date_format", "%Y-%m-%d %H:%M:%S")

    @property
    def config_file(self) -> Optional[Path]:
        """Get the configuration file path.

        Returns:
            Path to configuration file
        """
        return self._config_file

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary.

        Returns:
            Configuration as dictionary
        """
        return self._config.copy()

    def __repr__(self) -> str:
        """Return string representation of the configuration.

        Returns:
            String representation
        """
        return f"Config(file={self._config_file})"
