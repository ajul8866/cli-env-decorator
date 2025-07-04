"""Data models for the cli_env_decorator package."""

from __future__ import annotations

import os
from typing import Dict, List, Optional

from pydantic import BaseModel, Field, SecretStr, field_validator, model_validator


class EnvironmentVariable(BaseModel):
    """Represents a single environment variable to be displayed."""

    key: str = Field(..., description="The key of the environment variable")
    value: SecretStr = Field(..., description="The value of the environment variable")
    display_name: Optional[str] = Field(
        None, description="Optional custom name for display"
    )
    group: Optional[str] = Field(
        None, description="Optional group name for the variable"
    )

    @property
    def name(self) -> str:
        """Returns the display name for the variable, using a custom name if set."""
        return self.display_name or self.key

    @property
    def safe_value(self) -> str:
        """Returns the value as a string."""
        return self.value.get_secret_value()


class DisplayGroup(BaseModel):
    """Represents a group of environment variables to be displayed together."""

    name: str = Field(..., description="The name of the group")
    variables: List[EnvironmentVariable] = Field(
        default_factory=list, description="List of variables in the group"
    )
    enabled: bool = Field(
        True, description="Whether this group should be displayed"
    )


class DisplayConfig(BaseModel):
    """Configuration for how and which environment variables are displayed."""

    enabled_keys: List[str] = Field(
        default_factory=list,
        description="A list of keys for environment variables to display",
    )
    key_groups: Dict[str, List[str]] = Field(
        default_factory=dict,
        description="A mapping of group names to lists of keys",
    )
    formatting: Dict[str, str] = Field(
        default_factory=dict,
        description="A mapping of display elements (title, border, etc.) to their formatting strings",
    )

    @model_validator(mode="before")
    @classmethod
    def validate_config(cls, values):
        """Validate the configuration to ensure consistency."""
        # Ensure enabled_keys contains all keys from key_groups
        if not isinstance(values, dict):
            return values

        enabled_keys = set(values.get("enabled_keys", []))
        key_groups = values.get("key_groups", {})
        for group_keys in key_groups.values():
            for key in group_keys:
                if key not in enabled_keys:
                    enabled_keys.add(key)

        values["enabled_keys"] = sorted(list(enabled_keys))
        return values

    @field_validator("enabled_keys", mode="before")
    @classmethod
    def validate_enabled_keys(cls, v):
        """Ensure enabled_keys is a list of strings."""
        if v is None:
            return []
        if isinstance(v, str):
            # Split comma-separated string into a list
            return [key.strip() for key in v.split(",") if key.strip()]
        if isinstance(v, dict):
            # Convert dict values to a list of keys
            return list(v.keys())
        return list(v) if v else []

    @field_validator("key_groups", mode="before")
    @classmethod
    def validate_key_groups(cls, v):
        """Ensure key_groups is a dictionary of lists."""
        if v is None:
            return {}
        if not isinstance(v, dict):
            raise ValueError("key_groups must be a dictionary")
        return {str(k): list(v_val) if isinstance(v_val, (list, tuple)) else [] for k, v_val in v.items()}

    @field_validator("formatting", mode="before")
    @classmethod
    def validate_formatting(cls, v):
        """Ensure formatting is a dictionary of strings."""
        if v is None:
            return {}
        if not isinstance(v, dict):
            raise ValueError("formatting must be a dictionary")
        return {str(k): str(v_val) for k, v_val in v.items()}

    def is_key_enabled(self, key: str) -> bool:
        """Check if a key is enabled for display."""
        return key in self.enabled_keys

    def get_key_group(self, key: str) -> Optional[str]:
        """Get the group name for a key, if it exists."""
        for group_name, keys in self.key_groups.items():
            if key in keys:
                return group_name
        return None


class EnvironmentConfig(BaseModel):
    """Configuration for the environment source."""

    file_path: Optional[str] = Field(
        None,
        description="Path to the environment file (e.g., .env). If None, uses current environment.",
    )
    prefix: Optional[str] = Field(
        None, description="Optional prefix to filter environment variables"
    )
    dotenv_path: Optional[str] = Field(
        None, description="Alias for file_path for compatibility"
    )
    load_timeout: Optional[float] = Field(
        5.0, description="Timeout in seconds for loading environment file"
    )

    @model_validator(mode="before")
    @classmethod
    def populate_file_path(cls, values):
        """Set file_path from dotenv_path if provided."""
        if isinstance(values, dict):
            dotenv_path = values.get("dotenv_path")
            if dotenv_path and not values.get("file_path"):
                values["file_path"] = dotenv_path
        return values

    @field_validator("file_path", mode="before")
    @classmethod
    def validate_file_path(cls, v):
        """Normalize the file path."""
        if v is None:
            return None
        return str(v)

    @field_validator("load_timeout", mode="before")
    @classmethod
    def validate_load_timeout(cls, v):
        """Ensure load_timeout is a positive float."""
        if v is None:
            return 5.0
        try:
            return float(v)
        except (ValueError, TypeError):
            raise ValueError("load_timeout must be a number")

    @property
    def use_dotenv(self) -> bool:
        """Check if a dotenv file should be used."""
        return self.file_path is not None and os.path.isfile(self.file_path)


class DisplaySettings(BaseModel):
    """High-level settings for the CLI decorator display."""

    show_title: bool = Field(True, description="Whether to show the title")
    show_border: bool = Field(True, description="Whether to show the border")
    position: str = Field(
        "bottom", description="Where to display the decoration (top or bottom)"
    )
    max_width: Optional[int] = Field(
        None, description="Maximum width of the display. If None, auto-detect terminal width"
    )
    refresh_interval: Optional[float] = Field(
        None, description="Interval in seconds to refresh the display. If None, no refresh"
    )

    @field_validator("position", mode="before")
    @classmethod
    def validate_position(cls, v):
        """Ensure position is 'top' or 'bottom'."""
        if isinstance(v, str):
            v = v.lower()
            if v not in ("top", "bottom"):
                raise ValueError("position must be 'top' or 'bottom'")
            return v
        raise ValueError("position must be a string")

    @field_validator("max_width", mode="before")
    @classmethod
    def validate_max_width(cls, v):
        """Ensure max_width is a positive integer or None."""
        if v is None:
            return None
        try:
            width = int(v)
            if width <= 0:
                raise ValueError("max_width must be positive")
            return width
        except (ValueError, TypeError):
            raise ValueError("max_width must be an integer")

    @field_validator("refresh_interval", mode="before")
    @classmethod
    def validate_refresh_interval(cls, v):
        """Ensure refresh_interval is a positive float or None."""
        if v is None:
            return None
        try:
            interval = float(v)
            if interval <= 0:
                raise ValueError("refresh_interval must be positive")
            return interval
        except (ValueError, TypeError):
            raise ValueError("refresh_interval must be a number")


class Settings(BaseModel):
    """Main settings class that combines all configuration."""

    display: DisplayConfig = Field(
        default_factory=DisplayConfig, description="Display configuration"
    )
    environment: EnvironmentConfig = Field(
        default_factory=EnvironmentConfig, description="Environment configuration"
    )
    display_settings: DisplaySettings = Field(
        default_factory=DisplaySettings, description="Display settings"
    )
    watch_file: bool = Field(
        False, description="Whether to watch the environment file for changes"
    )
    cache_enabled: bool = Field(
        True, description="Whether to cache environment variables"
    )
    interactive: bool = Field(
        False, description="Whether to run in interactive mode"
    )
    quiet: bool = Field(False, description="Suppress all output")
    verbose: bool = Field(False, description="Enable verbose output")
