"""Configuration management for CLI Environment Decorator.

This module handles loading, validating, and managing the configuration
for the environment decorator.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import yaml

from cli_env_decorator.defaults import DEFAULT_CONFIG, DEFAULT_CONFIG_FILE
from cli_env_decorator.exceptions import ConfigError

logger = logging.getLogger(__name__)


class Config:
    """Manages configuration for the CLI Environment Decorator."""

    def __init__(self, config_path: Optional[Union[str, Path]] = None) -> None:
        """Initialize configuration.

        Args:
            config_path: Path to config file. If None, looks for default file.
        """
        self._config_path = Path(config_path) if config_path else None
        self._config: Dict[str, Any] = DEFAULT_CONFIG.copy()
        self._load_config()

    def _load_config(self) -> None:
        """Load configuration from file or use defaults."""
        config_file = self._find_config_file()
        if not config_file or not config_file.exists():
            logger.debug("No config file found, using defaults")
            return

        try:
            with open(config_file, "r", encoding="utf-8") as f:
                user_config = yaml.safe_load(f) or {}
            self._merge_config(user_config)
            logger.info(f"Loaded configuration from {config_file}")
        except Exception as e:
            raise ConfigError(f"Failed to load config from {config_file}: {e}")

    def _find_config_file(self) -> Optional[Path]:
        """Find the configuration file in standard locations."""
        if self._config_path:
            return self._config_path

        # Check current directory
        config_file = Path.cwd() / DEFAULT_CONFIG_FILE
        if config_file.exists():
            return config_file

        # Check home directory
        config_file = Path.home() / DEFAULT_CONFIG_FILE
        if config_file.exists():
            return config_file

        return None

    def _merge_config(self, user_config: Dict[str, Any]) -> None:
        """Merge user configuration with defaults."""
        def _merge(base: Dict[str, Any], update: Dict[str, Any]) -> Dict[str, Any]:
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    base[key] = _merge(base[key], value)
                else:
                    base[key] = value
            return base

        self._config = _merge(self._config, user_config)

    @property
    def env_file(self) -> str:
        """Get the environment file path."""
        return self._config.get("env_file", ".env")

    @property
    def display_keys(self) -> List[str]:
        """Get the list of keys to display."""
        return self._config.get("display_keys", ["*"])

    @property
    def display_format(self) -> str:
        """Get the display format string."""
        return self._config.get("display_format", "{key}: {value}")

    @property
    def separator(self) -> str:
        """Get the separator between variables."""
        return self._config.get("separator", " | ")

    @property
    def position(self) -> str:
        """Get the display position ('top' or 'bottom')."""
        return self._config.get("position", "bottom").lower()

    @property
    def color(self) -> str:
        """Get the default color."""
        return self._config.get("color", "cyan")

    @property
    def style(self) -> str:
        """Get the default style."""
        return self._config.get("style", "bold")

    @property
    def group_config(self) -> Dict[str, Dict[str, Any]]:
        """Get the group configuration."""
        return self._config.get("group", {})

    def get_group_config(self, key: str) -> Optional[Dict[str, Any]]:
        """Get configuration for a specific group."""
        key_lower = key.lower()
        for group_name, group_config in self.group_config.items():
            if key_lower.startswith(group_name.lower()):
                return group_config
        return None

    def validate(self) -> None:
        """Validate the configuration."""
        if self.position not in ("top", "bottom"):
            raise ConfigError(f"Invalid position: {self.position}. Must be 'top' or 'bottom'")

        if not isinstance(self.display_keys, list):
            raise ConfigError("display_keys must be a list")

        if not all(isinstance(k, str) for k in self.display_keys):
            raise ConfigError("All display_keys must be strings")

    def to_dict(self) -> Dict[str, Any]:
        """Return configuration as a dictionary."""
        return self._config.copy()
