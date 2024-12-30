"""
Configuration management for CLI Env Decorator.

This module handles loading and validating configuration from files.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from .defaults import DEFAULT_CONFIG_PATH, get_default_config
from .exceptions import ConfigurationError, ValidationError
from .io import ensure_directory_exists, is_file_readable, load_json_file


class Config:
    """Configuration manager for the CLI Env Decorator."""

    def __init__(self, config_data: Optional[Dict[str, Any]] = None):
        """
        Initialize Config with optional configuration data.

        Args:
            config_data: Optional dictionary with configuration values.
                        If not provided, default values will be used.
        """
        self._data = config_data or {}
        self._validate_config_data(self._data)

    @property
    def data(self) -> Dict[str, Any]:
        """Get the configuration data."""
        return self._data.copy()

    @property
    def display_keys(self) -> List[str]:
        """Get the list of keys to display."""
        return self._data.get("display_keys", [])

    @property
    def group_separator(self) -> str:
        """Get the group separator string."""
        return self._data.get("group_separator", ":")

    @property
    def source_file(self) -> Optional[str]:
        """Get the source file path."""
        return self._data.get("source_file")

    @property
    def footer_style(self) -> Dict[str, Any]:
        """Get the footer style configuration."""
        return self._data.get("footer_style", {})

    @property
    def key_format(self) -> str:
        """Get the key format string."""
        return self._data.get("key_format", "{}")

    @property
    def value_format(self) -> str:
        """Get the value format string."""
        return self._data.get("value_format", "{}")

    @property
    def mask_values(self) -> bool:
        """Get whether to mask values in output."""
        return self._data.get("mask_values", False)

    @property
    def mask_char(self) -> str:
        """Get the character to use for masking."""
        return self._data.get("mask_char", "*")

    @classmethod
    def from_file(cls, config_path: Optional[str] = None) -> Config:
        """
        Load configuration from a file.

        Args:
            config_path: Path to configuration file. If None, uses default.

        Returns:
            Config instance

        Raises:
            ConfigurationError: If the configuration file cannot be loaded
                               or is invalid.
        """
        # Use default path if none provided
        if config_path is None:
            config_path = DEFAULT_CONFIG_PATH

        # Convert to Path object for easier handling
        config_path = Path(config_path)

        # If file doesn't exist, return default config
        if not config_path.exists():
            return cls(get_default_config())

        # Validate file permissions
        if not is_file_readable(config_path):
            raise ConfigurationError(f"Configuration file is not readable: {config_path}")

        try:
            config_data = load_json_file(config_path)
            if not isinstance(config_data, dict):
                raise ConfigurationError(
                    f"Configuration file must contain a JSON object, got {type(config_data).__name__}"
                )
            return cls(config_data)
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Invalid JSON in configuration file {config_path}: {e}")
        except Exception as e:
            raise ConfigurationError(f"Error loading configuration from {config_path}: {e}")

    def save(self, config_path: Optional[str] = None) -> None:
        """
        Save configuration to a file.

        Args:
            config_path: Path to save the configuration. If None,
                        uses the default path.

        Raises:
            ConfigurationError: If the configuration cannot be saved.
        """
        # Use default path if none provided
        if config_path is None:
            config_path = DEFAULT_CONFIG_PATH

        # Convert to Path object for easier handling
        config_path = Path(config_path)

        try:
            # Ensure parent directory exists
            ensure_directory_exists(config_path.parent)

            # Validate data before saving
            self._validate_config_data(self._data)

            # Write to file
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2)
        except Exception as e:
            raise ConfigurationError(f"Error saving configuration to {config_path}: {e}")

    def update(self, **kwargs) -> None:
        """
        Update configuration with new values.

        Args:
            **kwargs: Configuration key-value pairs to update.

        Raises:
            ValidationError: If any of the provided values are invalid.
        """
        # Create a copy of current data for validation
        updated_data = self._data.copy()
        updated_data.update(kwargs)

        # Validate the updated data
        self._validate_config_data(updated_data)

        # Apply updates if validation passed
        self._data.update(kwargs)

    def reset(self) -> None:
        """Reset configuration to default values."""
        self._data = get_default_config()

    def _validate_config_data(self, config_data: Dict[str, Any]) -> None:
        """
        Validate configuration data.

        Args:
            config_data: Configuration data to validate.

        Raises:
            ValidationError: If the configuration data is invalid.
        """
        if not isinstance(config_data, dict):
            raise ValidationError(f"Configuration must be a dictionary, got {type(config_data).__name__}")

        # Validate display_keys
        display_keys = config_data.get("display_keys", [])
        if not isinstance(display_keys, list):
            raise ValidationError("display_keys must be a list")

        if not all(isinstance(key, str) for key in display_keys):
            raise ValidationError("All display_keys must be strings")

        # Validate group_separator
        group_separator = config_data.get("group_separator", ":")
        if not isinstance(group_separator, str):
            raise ValidationError("group_separator must be a string")

        # Validate source_file
        source_file = config_data.get("source_file")
        if source_file is not None and not isinstance(source_file, str):
            raise ValidationError("source_file must be a string if provided")

        # Validate footer_style
        footer_style = config_data.get("footer_style", {})
        if not isinstance(footer_style, dict):
            raise ValidationError("footer_style must be a dictionary")

        # Validate key_format and value_format
        key_format = config_data.get("key_format", "{}")
        value_format = config_data.get("value_format", "{}")

        if not isinstance(key_format, str):
            raise ValidationError("key_format must be a string")

        if not isinstance(value_format, str):
            raise ValidationError("value_format must be a string")

        # Validate mask_values and mask_char
        mask_values = config_data.get("mask_values", False)
        if not isinstance(mask_values, bool):
            raise ValidationError("mask_values must be a boolean")

        mask_char = config_data.get("mask_char", "*")
        if not isinstance(mask_char, str) or len(mask_char) != 1:
            raise ValidationError("mask_char must be a single character")
