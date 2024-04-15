from __future__ import annotations

import os
from typing import Dict, List, Optional, Sequence

from pydantic import BaseModel, Field, ValidationError, validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class DisplayConfig(BaseModel):
    """Configuration for how environment variables are displayed."""

    # Keys to display from the loaded environment variables
    keys: Sequence[str] = Field(
        default_factory=list,
        description="List of environment variable keys to display. Supports .NET style nested keys with ':'.",
    )

    # Display formatting
    show_keys: bool = Field(
        default=True,
        description="Whether to show the variable keys in the display. If False, only values are shown.",
    )

    # Separator between key and value
    separator: str = Field(
        default="=",
        description="String to use as a separator between the key and value.",
    )

    # Border style for the footer
    border_style: str = Field(
        default="single",
        description="Style for the footer border ('single', 'double', 'none').",
    )

    # Colors (using standard terminal color names)
    key_color: Optional[str] = Field(
        default="cyan",
        description="Terminal color for the keys (e.g., 'red', 'green', 'cyan', 'bold').",
    )
    value_color: Optional[str] = Field(
        default=None,
        description="Terminal color for the values. If None, uses the terminal's default.",
    )

    @validator("keys")
    def keys_must_not_be_empty(cls, v):
        if not v:
            raise ValueError("'keys' cannot be empty. Provide at least one key to display.")
        return list(v)


class AppConfig(BaseSettings):
    """Overall application configuration, loaded from a file."""

    display: DisplayConfig = Field(
        default_factory=DisplayConfig,
        description="Configuration for displaying environment variables.",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        # This allows pydantic to populate display fields from FLAT env vars
        # e.g., CLI_ENV_DECORATOR__DISPLAY__KEYS="KEY1,KEY2"
        env_prefix="CLI_ENV_DECORATOR",
        extra="forbid",
        case_sensitive=False,
    )

    @classmethod
    def load_from_path(cls, config_path: str) -> AppConfig:
        """Loads configuration from a specified TOML file path.

        Args:
            config_path: The path to the TOML configuration file.

        Returns:
            An instance of AppConfig.

        Raises:
            FileNotFoundError: If the config file does not exist.
            ValidationError: If the config file is invalid.
        """
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        try:
            return cls(_env_file=config_path)  # type: ignore
        except ValidationError as e:
            raise ValidationError(f"Invalid configuration in {config_path}", e.errors())
        except Exception as e:
            # Catch potential errors from toml library or other issues
            raise ValueError(f"Could not parse configuration file {config_path}: {e}")
