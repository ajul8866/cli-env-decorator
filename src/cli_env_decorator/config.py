"""Configuration management for cli-env-decorator."""
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import toml

from cli_env_decorator.defaults import DEFAULT_CONFIG, DEFAULT_KEYS_TO_DISPLAY
from cli_env_decorator.exceptions import ConfigError


class Config:
    """Manages configuration for the environment decorator."""

    def __init__(
        self,
        source_file: Union[str, Path] = ".env",
        variables_to_display: Optional[List[str]] = None,
        display_format: str = "KEY = VALUE",
        footer_style: Optional[Dict[str, Any]] = None,
    ):
        self.source_file: Path = Path(source_file)
        self.variables_to_display: List[str] = variables_to_display or []
        self.display_format: str = display_format
        self.footer_style: Dict[str, Any] = footer_style or DEFAULT_CONFIG["footer_style"]

    @classmethod
    def from_dict(cls, data: Dict[str, Any], **overrides) -> "Config":
        """Create a Config object from a dictionary."""
        source_file = overrides.get(
            "source_file", data.get("source_file", DEFAULT_CONFIG["source_file"])
        )
        variables_to_display = data.get(
            "variables_to_display", DEFAULT_CONFIG["variables_to_display"]
        )
        display_format = data.get(
            "display_format", DEFAULT_CONFIG["display_format"]
        )
        footer_style = data.get(
            "footer_style", DEFAULT_CONFIG["footer_style"]
        )

        return cls(
            source_file=source_file,
            variables_to_display=variables_to_display,
            display_format=display_format,
            footer_style=footer_style,
        )

    @classmethod
    def from_file(cls, config_path: Union[str, Path], **overrides) -> "Config":
        """Load configuration from a TOML file."""
        config_path = Path(config_path)
        if not config_path.is_file():
            # Use defaults if config file doesn't exist
            return cls(**overrides)

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = toml.load(f)
            # The top-level key in the toml file is expected to be 'tool.cli_env_decorator'
            decorator_config = data.get("tool", {}).get("cli_env_decorator", {})
            return cls.from_dict(decorator_config, **overrides)
        except toml.TomlDecodeError as e:
            raise ConfigError(f"Could not parse config file '{config_path}': {e}") from e
        except Exception as e:
            raise ConfigError(f"Could not read config file '{config_path}': {e}") from e

    def validate(self) -> None:
        """Validate the configuration."""
        if not self.source_file:
            raise ConfigError("Source file path cannot be empty.")

        if not isinstance(self.variables_to_display, list):
            raise ConfigError("'variables_to_display' must be a list of strings.")

        if not self.display_format:
            raise ConfigError("'display_format' cannot be empty.")

        valid_placeholders = {"key", "value", "group"}
        format_placeholders = {
            part.strip("{}").lower() for part in self.display_format.split() if "{}" in part
        }
        if not format_placeholders.issubset(valid_placeholders):
            raise ConfigError(
                f"Invalid placeholders in 'display_format'. Allowed: {valid_placeholders}"
            )

    def to_dict(self) -> Dict[str, Any]:
        """Serialize the configuration to a dictionary."""
        return {
            "source_file": str(self.source_file),
            "variables_to_display": self.variables_to_display,
            "display_format": self.display_format,
            "footer_style": self.footer_style,
        }

    def get_variable_groups(self) -> Dict[str, List[str]]:
        """Group variables by their .NET-style prefix."""
        groups = {}
        for var in self.variables_to_display:
            if ":" in var:
                group, key = var.split(":", 1)
                if group not in groups:
                    groups[group] = []
                groups[group].append(key)
        return groups
