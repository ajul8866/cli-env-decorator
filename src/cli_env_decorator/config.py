"""Configuration management module."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from .defaults import DEFAULT_CONFIG
from .loader import FileLoader
from .renderer import StringRenderer


class ConfigManager:
    """Manages configuration for the CLI environment decorator."""

    def __init__(self, config_file: Optional[Union[str, Path]] = None):
        """Initialize the configuration manager.

        Args:
            config_file: Path to the configuration file.
        """
        self.config_file = Path(config_file) if config_file else None
        self._loader = FileLoader()
        self._renderer = StringRenderer()
        self._config: Dict[str, Any] = DEFAULT_CONFIG.copy()

    def load_config(self, file_path: Optional[Union[str, Path]] = None) -> None:
        """Load configuration from a file.

        Args:
            file_path: Path to the configuration file. If None, uses the instance's config_file.
        """
        path = Path(file_path) if file_path else self.config_file
        if not path or not path.exists():
            return

        try:
            loaded_config = self._loader.load_json_file(path)
            self._config.update(loaded_config)
        except Exception as e:
            raise ValueError(f"Failed to load configuration file '{path}': {e}")

    def get(self, key: str, default: Optional[Any] = None) -> Any:
        """Get a configuration value.

        Args:
            key: The configuration key (supports dot notation).
            default: Default value if the key is not found.

        Returns:
            The configuration value or default.
        """
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any) -> None:
        """Set a configuration value.

        Args:
            key: The configuration key (supports dot notation).
            value: The value to set.
        """
        keys = key.split('.')
        config = self._config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    def get_display_keys(self) -> List[str]:
        """Get the list of keys to display.

        Returns:
            List of environment variable keys to display.
        """
        return self.get('display_keys', [])

    def get_format_template(self) -> str:
        """Get the format template for display.

        Returns:
            The format template string.
        """
        return self.get('format_template', '{key}={value}')

    def get_separator(self) -> str:
        """Get the separator for multiple variables.

        Returns:
            The separator string.
        """
        return self.get('separator', ' | ')

    def save(self, file_path: Optional[Union[str, Path]] = None) -> None:
        """Save the current configuration to a file.

        Args:
            file_path: Path to save the configuration. If None, uses the instance's config_file.
        """
        path = Path(file_path) if file_path else self.config_file
        if not path:
            raise ValueError("No config file specified")

        try:
            with open(path, 'w') as f:
                json.dump(self._config, f, indent=2)
        except Exception as e:
            raise ValueError(f"Failed to save configuration to '{path}': {e}")
