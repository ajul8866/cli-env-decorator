import os
import json
from pathlib import Path
from typing import Dict, Any, Optional

from .loader import load_env_file


class Config:
    def __init__(self, config_file: Optional[Path] = None):
        self.config_file = config_file or Path.cwd() / '.envdecorator.json'
        self._config: Dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        """Load configuration from file."""
        if not self.config_file.exists():
            self._config = {
                "display": {
                    "keys": ["*"],
                    "exclude_keys": [],
                    "format": "{key}={value}"
                },
                "env_file": ".env",
                "style": {
                    "position": "bottom",
                    "color": "dim"
                }
            }
            return

        try:
            with open(self.config_file, 'r') as f:
                self._config = json.load(f)
        except (IOError, json.JSONDecodeError) as e:
            raise ValueError(f"Error loading config file {self.config_file}: {e}")

    def get_env_file(self) -> str:
        """Get the path to the environment file."""
        return self._config.get("env_file", ".env")

    def get_display_keys(self) -> list:
        """Get the list of keys to display."""
        return self._config.get("display", {}).get("keys", ["*"])

    def get_exclude_keys(self) -> list:
        """Get the list of keys to exclude from display."""
        return self._config.get("display", {}).get("exclude_keys", [])

    def get_format_string(self) -> str:
        """Get the format string for display."""
        return self._config.get("display", {}).get("format", "{key}={value}")

    def get_style_config(self) -> Dict[str, Any]:
        """Get the style configuration."""
        return self._config.get("style", {
            "position": "bottom",
            "color": "dim"
        })

    def get_display_config(self) -> Dict[str, Any]:
        """Get the display configuration."""
        return self._config.get("display", {})


def load_config(config_file: Optional[Path] = None) -> Config:
    """Load configuration from file or create default."""
    return Config(config_file)
